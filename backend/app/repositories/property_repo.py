from app.supabase_rest import SupabaseRestClient


class PropertyRepository:
    def __init__(self, client: SupabaseRestClient):
        self.client = client

    async def get_by_id(self, property_id: int) -> dict | None:
        rows, _ = await self.client.table(
            "properties_with_coords",
            filters={"id": f"eq.{property_id}"},
            limit=1,
        )
        return rows[0] if rows else None

    async def search(
        self,
        q: str | None = None,
        postcode: str | None = None,
        town: str | None = None,
        county: str | None = None,
        property_type: str | None = None,
        page: int = 1,
        page_size: int = 50,
    ) -> tuple[list[dict], int]:
        result = await self.client.rpc(
            "api_property_search",
            {
                "p_q": q,
                "p_postcode": postcode,
                "p_town": town,
                "p_county": county,
                "p_type": property_type,
                "p_page": page,
                "p_size": page_size,
            },
        )
        items = result.get("items", []) if isinstance(result, dict) else []
        total = result.get("total", 0) if isinstance(result, dict) else 0
        return items, total

    async def search_bbox(
        self,
        min_lat: float,
        min_lng: float,
        max_lat: float,
        max_lng: float,
        property_type: str | None = None,
        limit: int = 500,
    ) -> list[dict]:
        rows = await self.client.rpc(
            "properties_in_bbox",
            {
                "min_lat": min_lat,
                "min_lng": min_lng,
                "max_lat": max_lat,
                "max_lng": max_lng,
                "max_results": limit,
            },
        )
        items = []
        for row in rows or []:
            if property_type:
                types = [t.strip().upper() for t in property_type.split(",")]
                pt = (row.get("property_type") or "").strip()
                if pt not in types:
                    continue
            items.append({
                "id": row.get("property_id"),
                "full_address": row.get("full_address"),
                "property_type": row.get("property_type"),
                "postcode": row.get("postcode"),
                "lat": row.get("property_lat"),
                "lng": row.get("property_lng"),
            })
        return items

    async def search_nearby(
        self, lat: float, lng: float, radius: int = 1000
    ) -> list[dict]:
        rows = await self.client.rpc(
            "nearby_properties",
            {"lat": lat, "lng": lng, "radius_m": radius},
        )
        return [
            {
                "id": row.get("property_id"),
                "full_address": row.get("full_address"),
                "property_type": row.get("property_type"),
                "distance_m": row.get("distance_m"),
                "lat": row.get("property_lat"),
                "lng": row.get("property_lng"),
            }
            for row in rows or []
        ]

    async def search_by_address(self, query: str, limit: int = 10) -> list[dict]:
        rows = await self.client.rpc(
            "api_property_address_search",
            {"p_query": query, "p_limit": limit},
        )
        return rows or []
