from app.supabase_rest import SupabaseRestClient


class EPCRepository:
    def __init__(self, client: SupabaseRestClient):
        self.client = client

    async def get_by_lmk_key(self, lmk_key: str) -> dict | None:
        rows, _ = await self.client.table(
            "epc_certificates",
            filters={"lmk_key": f"eq.{lmk_key}"},
            limit=1,
        )
        return rows[0] if rows else None

    async def get_by_property_id(self, property_id: int) -> list[dict]:
        rows, _ = await self.client.table(
            "epc_certificates",
            filters={"property_id": f"eq.{property_id}"},
            order="lodgement_date.desc",
        )
        return rows or []

    async def search(
        self,
        postcode: str | None = None,
        energy_rating: str | None = None,
        property_type: str | None = None,
        built_form: str | None = None,
        min_floor_area: float | None = None,
        max_floor_area: float | None = None,
        construction_age_band: str | None = None,
        tenure: str | None = None,
        page: int = 1,
        page_size: int = 50,
    ) -> tuple[list[dict], int]:
        filters: dict[str, str] = {}
        if postcode:
            normalized = postcode.upper().replace(" ", "")
            filters["postcode"] = f"ilike.{normalized}%"
        if energy_rating:
            ratings = [r.strip().upper() for r in energy_rating.split(",")]
            filters["current_energy_rating"] = f"in.({','.join(ratings)})"
        if property_type:
            filters["property_type"] = f"ilike.{property_type}"
        if built_form:
            filters["built_form"] = f"ilike.{built_form}"
        if min_floor_area is not None:
            filters["total_floor_area"] = f"gte.{min_floor_area}"
        if max_floor_area is not None:
            # PostgREST allows multiple filters on same column using & syntax
            if "total_floor_area" in filters:
                filters["total_floor_area"] = filters["total_floor_area"]
                # Need separate filter - use and syntax
                filters["and"] = f"(total_floor_area.gte.{min_floor_area},total_floor_area.lte.{max_floor_area})"
                del filters["total_floor_area"]
            else:
                filters["total_floor_area"] = f"lte.{max_floor_area}"
        if construction_age_band:
            filters["construction_age_band"] = f"eq.{construction_age_band}"
        if tenure:
            filters["tenure"] = f"ilike.{tenure}"

        offset = (page - 1) * page_size
        rows, total = await self.client.table(
            "epc_certificates",
            filters=filters,
            order="lodgement_date.desc",
            limit=page_size,
            offset=offset,
            count=True,
        )
        return rows or [], total or 0

    async def get_area_stats(
        self, postcode_prefix: str | None = None, area_code: str | None = None
    ) -> dict:
        result = await self.client.rpc(
            "api_epc_area_stats",
            {"p_prefix": postcode_prefix, "p_area_code": area_code},
        )
        if isinstance(result, dict):
            return {
                "total_certificates": result.get("total_certificates", 0),
                "rating_distribution": result.get("rating_distribution", {}),
                "avg_efficiency": result.get("avg_efficiency"),
                "avg_floor_area": result.get("avg_floor_area"),
            }
        return {"total_certificates": 0, "rating_distribution": {}, "avg_efficiency": None, "avg_floor_area": None}
