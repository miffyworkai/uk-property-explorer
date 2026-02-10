from datetime import date, datetime

from sqlalchemy import BigInteger, CHAR, Date, DateTime, ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    property_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("properties.id"), nullable=False)
    transaction_uid: Mapped[str | None] = mapped_column(Text, unique=True)
    price: Mapped[int] = mapped_column(Integer, nullable=False)
    date_of_transfer: Mapped[date] = mapped_column(Date, nullable=False)
    property_type: Mapped[str | None] = mapped_column(CHAR(1))
    old_new: Mapped[str | None] = mapped_column(CHAR(1))
    duration: Mapped[str | None] = mapped_column(CHAR(1))
    ppd_category_type: Mapped[str | None] = mapped_column(CHAR(1))
    record_status: Mapped[str | None] = mapped_column(CHAR(1))
    created_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    property: Mapped["Property"] = relationship(back_populates="transactions")  # noqa: F821
