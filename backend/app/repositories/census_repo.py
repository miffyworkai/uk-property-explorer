from app.supabase_rest import SupabaseRestClient


class CensusRepository:
    def __init__(self, client: SupabaseRestClient):
        self.client = client

    async def get_metrics(
        self,
        area_code: str | None = None,
        category: str | None = None,
        metric_name: str | None = None,
        year: int | None = None,
    ) -> list[dict]:
        filters: dict[str, str] = {}
        if area_code:
            filters["area_code"] = f"eq.{area_code}"
        if category:
            filters["category"] = f"eq.{category}"
        if metric_name:
            filters["metric_name"] = f"eq.{metric_name}"
        if year:
            filters["year"] = f"eq.{year}"

        rows, _ = await self.client.table(
            "census_metrics",
            filters=filters,
            order="category,metric_name,year",
        )
        return [
            {
                "area_code": m.get("area_code"),
                "area_name": m.get("area_name"),
                "category": m.get("category"),
                "metric_name": m.get("metric_name"),
                "year": m.get("year"),
                "value": float(m["value"]) if m.get("value") is not None else None,
                "unit": m.get("unit"),
            }
            for m in rows or []
        ]

    async def get_area_profile(self, area_code: str) -> dict | None:
        rows = await self.client.rpc(
            "api_census_area_profile",
            {"p_area_code": area_code},
        )
        if not rows:
            return None
        return {
            "area_code": area_code,
            "area_name": rows[0].get("area_name") if rows else None,
            "metrics": [
                {
                    "area_code": m.get("area_code"),
                    "area_name": m.get("area_name"),
                    "category": m.get("category"),
                    "metric_name": m.get("metric_name"),
                    "year": m.get("year"),
                    "value": float(m["value"]) if m.get("value") is not None else None,
                    "unit": m.get("unit"),
                }
                for m in rows
            ],
        }

    async def get_categories(self) -> list[dict]:
        rows = await self.client.rpc("api_census_categories")
        return [{"category": row.get("category"), "metrics": row.get("metrics")} for row in rows or []]

    async def compare(self, area_codes: list[str], metric_name: str) -> list[dict]:
        code_list = ",".join(area_codes)
        rows, _ = await self.client.table(
            "census_metrics",
            filters={
                "area_code": f"in.({code_list})",
                "metric_name": f"eq.{metric_name}",
            },
            order="area_code,year",
        )
        return [
            {
                "area_code": m.get("area_code"),
                "area_name": m.get("area_name"),
                "category": m.get("category"),
                "metric_name": m.get("metric_name"),
                "year": m.get("year"),
                "value": float(m["value"]) if m.get("value") is not None else None,
                "unit": m.get("unit"),
            }
            for m in rows or []
        ]
