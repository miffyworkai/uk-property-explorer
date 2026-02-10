"""Client for the Land Registry Open Data API.

Used for incremental transaction sync (Phase 6).
Endpoint: https://landregistry.data.gov.uk/
"""

import httpx

BASE_URL = "https://landregistry.data.gov.uk/app/root/qonsole"
SPARQL_ENDPOINT = "https://landregistry.data.gov.uk/landregistry/query"


class LandRegistryClient:
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30.0)

    async def get_recent_transactions(
        self, postcode: str, limit: int = 100
    ) -> list[dict]:
        # TODO: Implement SPARQL query for recent transactions
        raise NotImplementedError("Land Registry API sync not yet implemented")

    async def close(self):
        await self.client.aclose()
