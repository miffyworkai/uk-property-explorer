from app.repositories.transaction_repo import TransactionRepository
from app.schemas.transaction import (
    TransactionResponse,
    TransactionHistory,
    PriceTrendPoint,
    AreaTransactionStats,
)


class TransactionService:
    def __init__(self, repo: TransactionRepository):
        self.repo = repo

    async def get_property_history(self, property_id: int) -> TransactionHistory:
        items = await self.repo.get_by_property_id(property_id)
        transactions = [TransactionResponse(**t) for t in items]

        price_change = None
        price_change_pct = None
        annualized_return = None

        if len(transactions) >= 2:
            newest = transactions[0]
            oldest = transactions[-1]
            price_change = newest.price - oldest.price
            if oldest.price > 0:
                price_change_pct = (price_change / oldest.price) * 100
                years = (newest.date_of_transfer - oldest.date_of_transfer).days / 365.25
                if years > 0:
                    annualized_return = ((newest.price / oldest.price) ** (1 / years) - 1) * 100

        return TransactionHistory(
            transactions=transactions,
            price_change=price_change,
            price_change_pct=round(price_change_pct, 2) if price_change_pct else None,
            annualized_return=round(annualized_return, 2) if annualized_return else None,
        )

    async def get_price_trend(
        self,
        postcode_prefix: str | None = None,
        district: str | None = None,
        property_type: str | None = None,
        from_year: int = 2000,
        to_year: int = 2026,
    ) -> list[PriceTrendPoint]:
        items = await self.repo.get_price_trend(
            postcode_prefix=postcode_prefix,
            district=district,
            property_type=property_type,
            from_year=from_year,
            to_year=to_year,
        )
        return [PriceTrendPoint(**item) for item in items]

    async def get_stats(self, postcode_prefix: str | None = None) -> AreaTransactionStats:
        data = await self.repo.get_stats(postcode_prefix)
        return AreaTransactionStats(**data)
