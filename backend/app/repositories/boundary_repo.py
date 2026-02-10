from app.supabase_rest import SupabaseRestClient


class BoundaryRepository:
    def __init__(self, client: SupabaseRestClient):
        self.client = client

    async def get_by_code(self, code: str) -> dict | None:
        rows = await self.client.rpc(
            "api_boundary_get_geojson",
            {"p_code": code},
        )
        if rows and len(rows) > 0:
            row = rows[0]
            return {
                "id": row.get("id"),
                "code": row.get("code"),
                "name": row.get("name"),
                "boundary_type": row.get("boundary_type"),
                "geojson": row.get("geojson"),
                "properties": row.get("properties"),
            }
        return None

    async def search(
        self,
        boundary_type: str | None = None,
        min_lat: float | None = None,
        min_lng: float | None = None,
        max_lat: float | None = None,
        max_lng: float | None = None,
        simplify: float = 0.001,
    ) -> list[dict]:
        rows = await self.client.rpc(
            "api_boundary_search_geojson",
            {
                "p_type": boundary_type,
                "p_min_lat": min_lat,
                "p_min_lng": min_lng,
                "p_max_lat": max_lat,
                "p_max_lng": max_lng,
                "p_simplify": simplify,
            },
        )
        return [
            {
                "id": row.get("id"),
                "code": row.get("code"),
                "name": row.get("name"),
                "boundary_type": row.get("boundary_type"),
                "geojson": row.get("geojson"),
            }
            for row in rows or []
        ]

    async def at_point(self, lat: float, lng: float, types: list[str] | None = None) -> list[dict]:
        type_array = types or ["lad", "ward", "constituency", "lsoa", "msoa", "region"]
        rows = await self.client.rpc(
            "boundaries_at_point",
            {"lat": lat, "lng": lng, "boundary_types": type_array},
        )
        return [
            {
                "id": row.get("boundary_id"),
                "code": row.get("code"),
                "name": row.get("name"),
                "boundary_type": row.get("boundary_type"),
            }
            for row in rows or []
        ]

    async def search_by_name(self, query: str, limit: int = 10) -> list[dict]:
        rows = await self.client.rpc(
            "api_boundary_name_search",
            {"p_query": query, "p_limit": limit},
        )
        return [
            {
                "id": row.get("id"),
                "code": row.get("code"),
                "name": row.get("name"),
                "boundary_type": row.get("boundary_type"),
            }
            for row in rows or []
        ]
