from app.supabase_rest import SupabaseRestClient


class PostcodeRepository:
    def __init__(self, client: SupabaseRestClient):
        self.client = client

    async def get_by_postcode(self, postcode: str) -> dict | None:
        rows, _ = await self.client.table(
            "postcodes_with_coords",
            select="postcode,postcode_display,lat,lng,easting,northing,country,region,county,district,ward,constituency,lsoa_code,msoa_code,imd_decile,imd_rank",
            filters={"postcode": f"eq.{postcode}"},
            limit=1,
        )
        return rows[0] if rows else None

    async def autocomplete(self, query: str, limit: int = 10) -> list[dict]:
        normalized = query.upper().replace(" ", "")
        rows, _ = await self.client.table(
            "postcodes",
            select="postcode,postcode_display,district,county",
            filters={"postcode": f"like.{normalized}%"},
            order="postcode",
            limit=limit,
        )
        return rows

    async def search_fuzzy(self, query: str, limit: int = 10) -> list[dict]:
        rows = await self.client.rpc(
            "api_postcode_fuzzy_search",
            {"p_query": query, "p_limit": limit},
        )
        return rows or []
