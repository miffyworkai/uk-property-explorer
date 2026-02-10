"""
Supabase REST client – talks to PostgREST over HTTPS (IPv4).

Used as the database access layer when a direct asyncpg connection
to Supabase is unavailable (IPv6-only host, no local IPv6 routing).
"""

from __future__ import annotations

import httpx

from app.config import settings


class SupabaseRestClient:
    """Thin wrapper around Supabase PostgREST / RPC endpoints."""

    def __init__(self) -> None:
        self.base_url = settings.supabase_url.rstrip("/")
        self.rest_url = f"{self.base_url}/rest/v1"
        self.headers = {
            "apikey": settings.supabase_anon_key,
            "Authorization": f"Bearer {settings.supabase_service_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        self._client: httpx.AsyncClient | None = None

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(timeout=30.0)
        return self._client

    async def close(self) -> None:
        if self._client and not self._client.is_closed:
            await self._client.aclose()

    # ---- Table queries via PostgREST ----

    async def table(
        self,
        table_name: str,
        *,
        select: str = "*",
        filters: dict[str, str] | None = None,
        order: str | None = None,
        limit: int | None = None,
        offset: int | None = None,
        count: bool = False,
    ) -> tuple[list[dict], int | None]:
        """
        Query a table/view via PostgREST.

        filters: dict of PostgREST filter expressions, e.g.
            {"postcode": "like.SW1A%", "id": "eq.42"}
        Returns (rows, total_count). total_count is None unless count=True.
        """
        client = await self._get_client()
        url = f"{self.rest_url}/{table_name}"
        params: dict[str, str] = {"select": select}
        if filters:
            params.update(filters)
        if order:
            params["order"] = order
        if limit is not None:
            params["limit"] = str(limit)
        if offset is not None:
            params["offset"] = str(offset)

        headers = dict(self.headers)
        if count:
            headers["Prefer"] = "count=exact"
            headers["Range-Unit"] = "items"

        resp = await client.get(url, headers=headers, params=params)
        resp.raise_for_status()

        total = None
        if count:
            cr = resp.headers.get("content-range", "")
            if "/" in cr:
                total_str = cr.split("/")[-1]
                total = int(total_str) if total_str != "*" else None

        return resp.json(), total

    # ---- RPC calls ----

    async def rpc(
        self,
        function_name: str,
        params: dict | None = None,
    ) -> list[dict] | dict | None:
        """Call a Postgres function via PostgREST RPC."""
        client = await self._get_client()
        url = f"{self.rest_url}/rpc/{function_name}"
        resp = await client.post(
            url, headers=self.headers, json=params or {},
        )
        resp.raise_for_status()
        return resp.json()

    # ---- Health check ----

    async def health(self) -> bool:
        """Check if PostgREST is reachable."""
        client = await self._get_client()
        try:
            resp = await client.get(
                f"{self.rest_url}/",
                headers=self.headers,
                timeout=5.0,
            )
            return resp.status_code == 200
        except Exception:
            return False
