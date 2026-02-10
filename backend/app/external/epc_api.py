"""Client for the EPC Open Data API.

Used for on-demand EPC lookups (Phase 6).
Endpoint: https://epc.opendatacommunities.org/api/v1
"""

import httpx

from app.config import settings

BASE_URL = "https://epc.opendatacommunities.org/api/v1"


class EPCAPIClient:
    def __init__(self):
        self.client = httpx.AsyncClient(
            timeout=30.0,
            headers={
                "Authorization": f"Basic {settings.epc_api_key}",
                "Accept": "application/json",
            },
        )

    async def search_domestic(
        self, postcode: str | None = None, address: str | None = None, size: int = 25
    ) -> list[dict]:
        # TODO: Implement EPC API search
        raise NotImplementedError("EPC API sync not yet implemented")

    async def close(self):
        await self.client.aclose()
