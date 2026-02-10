"""Synchronous REST client for data ingestion via Supabase PostgREST.

Uses httpx sync client (ingestion scripts are synchronous).
Reads credentials from the same .env used by the backend.
"""

import sys
import time
from pathlib import Path

import httpx

# Ensure app config is importable when run as a script
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from app.config import settings


class IngestionRestClient:
    """Sync wrapper around Supabase PostgREST for bulk data ingestion."""

    def __init__(self, timeout: float = 120.0) -> None:
        self.base_url = settings.supabase_url.rstrip("/")
        self.rest_url = f"{self.base_url}/rest/v1"
        self.headers = {
            "apikey": settings.supabase_anon_key,
            "Authorization": f"Bearer {settings.supabase_service_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        self._client = httpx.Client(timeout=timeout)

    def close(self) -> None:
        self._client.close()

    def health(self) -> bool:
        """Quick connectivity check."""
        try:
            resp = self._client.get(
                f"{self.rest_url}/",
                headers=self.headers,
                timeout=5.0,
            )
            return resp.status_code == 200
        except Exception:
            return False

    def _request_with_retry(
        self, method: str, url: str, *, headers: dict, json: object = None,
        params: dict | None = None, max_retries: int = 3,
    ) -> httpx.Response:
        """Make an HTTP request with retry on 5xx/connection errors."""
        for attempt in range(max_retries + 1):
            try:
                resp = self._client.request(
                    method, url, headers=headers, json=json, params=params,
                )
                if resp.status_code < 500 or attempt == max_retries:
                    resp.raise_for_status()
                    return resp
                # 5xx - retry after backoff
                wait = 2 ** attempt
                print(f"  Retry {attempt + 1}/{max_retries} after {resp.status_code}, waiting {wait}s...")
                time.sleep(wait)
            except (httpx.ConnectError, httpx.RemoteProtocolError) as e:
                if attempt == max_retries:
                    raise
                wait = 2 ** attempt
                print(f"  Retry {attempt + 1}/{max_retries} after {type(e).__name__}, waiting {wait}s...")
                time.sleep(wait)
        raise RuntimeError("Unreachable")

    def rpc(self, function_name: str, payload: dict | None = None) -> dict | list | None:
        """Call a Postgres function via PostgREST RPC."""
        url = f"{self.rest_url}/rpc/{function_name}"
        resp = self._request_with_retry("POST", url, headers=self.headers, json=payload or {})
        return resp.json()

    def bulk_upsert(
        self,
        table: str,
        records: list[dict],
        *,
        on_conflict: str | None = None,
        ignore_duplicates: bool = False,
    ) -> int:
        """POST a JSON array to a PostgREST table endpoint.

        Args:
            table: Table name.
            records: List of row dicts.
            on_conflict: Comma-separated column names for upsert merge.
            ignore_duplicates: If True, use resolution=ignore-duplicates.

        Returns:
            Number of records sent (PostgREST doesn't return affected count
            by default for bulk inserts without return=representation).
        """
        url = f"{self.rest_url}/{table}"
        headers = dict(self.headers)

        prefer_parts = []
        if on_conflict:
            prefer_parts.append("resolution=merge-duplicates")
            headers["Prefer"] = ",".join(prefer_parts)
            url += f"?on_conflict={on_conflict}"
        elif ignore_duplicates:
            headers["Prefer"] = "resolution=ignore-duplicates"

        resp = self._request_with_retry("POST", url, headers=headers, json=records)
        return len(records)

    def count(self, table: str, filters: dict[str, str] | None = None) -> int:
        """Get row count for a table with optional filters."""
        url = f"{self.rest_url}/{table}"
        headers = dict(self.headers)
        headers["Prefer"] = "count=exact"
        headers["Range-Unit"] = "items"
        params: dict[str, str] = {"select": "count"}
        if filters:
            params.update(filters)
        # Only request 0 rows, we just want the count header
        headers["Range"] = "0-0"
        resp = self._request_with_retry("GET", url, headers=headers, params=params)
        cr = resp.headers.get("content-range", "")
        if "/" in cr:
            total_str = cr.split("/")[-1]
            if total_str != "*":
                return int(total_str)
        return 0
