from datetime import datetime

from geoalchemy2 import Geography
from sqlalchemy import BigInteger, CHAR, DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Property(Base):
    __tablename__ = "properties"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    uprn: Mapped[str | None] = mapped_column(Text, unique=True)
    paon: Mapped[str | None] = mapped_column(Text)
    saon: Mapped[str | None] = mapped_column(Text)
    street: Mapped[str | None] = mapped_column(Text)
    locality: Mapped[str | None] = mapped_column(Text)
    town: Mapped[str | None] = mapped_column(Text)
    district: Mapped[str | None] = mapped_column(Text)
    county: Mapped[str | None] = mapped_column(Text)
    postcode: Mapped[str | None] = mapped_column(Text, ForeignKey("postcodes.postcode"))
    full_address: Mapped[str] = mapped_column(Text, nullable=False)
    location: Mapped[str | None] = mapped_column(Geography("POINT", srid=4326))
    property_type: Mapped[str | None] = mapped_column(CHAR(1))
    created_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    postcode_ref: Mapped["Postcode | None"] = relationship(back_populates="properties")  # noqa: F821
    transactions: Mapped[list["Transaction"]] = relationship(back_populates="property")  # noqa: F821
    epc_certificates: Mapped[list["EPCCertificate"]] = relationship(back_populates="property")  # noqa: F821
