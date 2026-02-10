from app.supabase_rest import SupabaseRestClient


class TransactionRepository:
    def __init__(self, client: SupabaseRestClient):
        self.client = client

    async def get_by_property_id(self, property_id: int) -> list[dict]:
        rows, _ = await self.client.table(
            "transactions",
            select="id,property_id,price,date_of_transfer,property_type,old_new,duration",
            filters={"property_id": f"eq.{property_id}"},
            order="date_of_transfer.desc",
        )
        return rows or []

    async def get_price_trend(
        self,
        postcode_prefix: str | None = None,
        district: str | None = None,
        property_type: str | None = None,
        from_year: int = 2000,
        to_year: int = 2026,
    ) -> list[dict]:
        if postcode_prefix:
            rows = await self.client.rpc(
                "area_price_trend",
                {
                    "area_postcode_prefix": postcode_prefix.upper().replace(" ", ""),
                    "year_from": from_year,
                    "year_to": to_year,
                },
            )
            items = []
            for row in rows or []:
                if property_type:
                    pt = (row.get("prop_type") or "").strip()
                    if pt not in property_type.upper().split(","):
                        continue
                items.append({
                    "year": row.get("trend_year"),
                    "quarter": row.get("trend_quarter"),
                    "avg_price": float(row["avg_price"]) if row.get("avg_price") else None,
                    "median_price": float(row["median_price"]) if row.get("median_price") else None,
                    "transaction_count": row.get("transaction_count"),
                    "property_type": row.get("prop_type"),
                })
            return items

        rows = await self.client.rpc(
            "api_transaction_price_trend_district",
            {
                "p_district": district,
                "p_type": property_type,
                "p_from_year": from_year,
                "p_to_year": to_year,
            },
        )
        return [
            {
                "year": row.get("year"),
                "quarter": row.get("quarter"),
                "avg_price": float(row["avg_price"]) if row.get("avg_price") else None,
                "median_price": None,
                "transaction_count": row.get("transaction_count"),
                "property_type": row.get("property_type"),
            }
            for row in rows or []
        ]

    async def get_recent(
        self, postcode_prefix: str | None = None, limit: int = 20
    ) -> list[dict]:
        rows = await self.client.rpc(
            "api_transaction_recent",
            {"p_prefix": postcode_prefix, "p_limit": limit},
        )
        return rows or []

    async def get_stats(self, postcode_prefix: str | None = None) -> dict:
        rows = await self.client.rpc(
            "api_transaction_stats",
            {"p_prefix": postcode_prefix},
        )
        if rows and len(rows) > 0:
            row = rows[0]
            return {
                "total_transactions": row.get("total_transactions", 0),
                "avg_price": float(row["avg_price"]) if row.get("avg_price") else None,
                "median_price": None,
                "min_price": row.get("min_price"),
                "max_price": row.get("max_price"),
            }
        return {"total_transactions": 0, "avg_price": None, "median_price": None, "min_price": None, "max_price": None}
