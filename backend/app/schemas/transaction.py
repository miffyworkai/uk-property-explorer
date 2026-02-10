from datetime import date

from pydantic import BaseModel


class TransactionResponse(BaseModel):
    id: int
    property_id: int
    price: int
    date_of_transfer: date
    property_type: str | None = None
    old_new: str | None = None
    duration: str | None = None


class TransactionHistory(BaseModel):
    transactions: list[TransactionResponse]
    price_change: int | None = None
    price_change_pct: float | None = None
    annualized_return: float | None = None


class PriceTrendPoint(BaseModel):
    year: int
    quarter: int
    avg_price: float
    median_price: float
    transaction_count: int
    property_type: str | None = None


class AreaTransactionStats(BaseModel):
    total_transactions: int
    avg_price: float | None = None
    median_price: float | None = None
    min_price: int | None = None
    max_price: int | None = None
