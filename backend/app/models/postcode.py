from datetime import date, datetime

from geoalchemy2 import Geography
from sqlalchemy import Date, DateTime, Integer, SmallInteger, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Postcode(Base):
    __tablename__ = "postcodes"

    postcode: Mapped[str] = mapped_column(Text, primary_key=True)
    postcode_display: Mapped[str] = mapped_column(Text, nullable=False)
    location: Mapped[str] = mapped_column(Geography("POINT", srid=4326), nullable=False)
    easting: Mapped[int | None] = mapped_column(Integer)
    northing: Mapped[int | None] = mapped_column(Integer)
    country: Mapped[str | None] = mapped_column(Text)
    region: Mapped[str | None] = mapped_column(Text)
    county: Mapped[str | None] = mapped_column(Text)
    district: Mapped[str | None] = mapped_column(Text)
    ward: Mapped[str | None] = mapped_column(Text)
    parish: Mapped[str | None] = mapped_column(Text)
    constituency: Mapped[str | None] = mapped_column(Text)
    lsoa_code: Mapped[str | None] = mapped_column(Text)
    msoa_code: Mapped[str | None] = mapped_column(Text)
    imd_decile: Mapped[int | None] = mapped_column(SmallInteger)
    imd_rank: Mapped[int | None] = mapped_column(Integer)
    date_introduced: Mapped[date | None] = mapped_column(Date)
    date_terminated: Mapped[date | None] = mapped_column(Date)
    created_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    properties: Mapped[list["Property"]] = relationship(back_populates="postcode_ref")  # noqa: F821
