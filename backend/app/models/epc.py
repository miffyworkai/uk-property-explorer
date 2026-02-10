from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import BigInteger, CHAR, Date, DateTime, ForeignKey, Numeric, SmallInteger, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class EPCCertificate(Base):
    __tablename__ = "epc_certificates"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    lmk_key: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    property_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("properties.id"))
    uprn: Mapped[str | None] = mapped_column(Text)
    address1: Mapped[str | None] = mapped_column(Text)
    address2: Mapped[str | None] = mapped_column(Text)
    address3: Mapped[str | None] = mapped_column(Text)
    postcode: Mapped[str | None] = mapped_column(Text)
    posttown: Mapped[str | None] = mapped_column(Text)

    # Energy ratings
    current_energy_rating: Mapped[str | None] = mapped_column(CHAR(1))
    potential_energy_rating: Mapped[str | None] = mapped_column(CHAR(1))
    current_energy_efficiency: Mapped[int | None] = mapped_column(SmallInteger)
    potential_energy_efficiency: Mapped[int | None] = mapped_column(SmallInteger)
    environment_impact_current: Mapped[int | None] = mapped_column(SmallInteger)
    environment_impact_potential: Mapped[int | None] = mapped_column(SmallInteger)
    energy_consumption_current: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    energy_consumption_potential: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    co2_emissions_current: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    co2_emissions_potential: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))

    # Property characteristics
    property_type: Mapped[str | None] = mapped_column(Text)
    built_form: Mapped[str | None] = mapped_column(Text)
    total_floor_area: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    floor_level: Mapped[str | None] = mapped_column(Text)
    flat_top_storey: Mapped[str | None] = mapped_column(Text)
    flat_storey_count: Mapped[int | None] = mapped_column(SmallInteger)
    extension_count: Mapped[int | None] = mapped_column(SmallInteger)
    number_habitable_rooms: Mapped[int | None] = mapped_column(SmallInteger)
    number_heated_rooms: Mapped[int | None] = mapped_column(SmallInteger)
    number_open_fireplaces: Mapped[int | None] = mapped_column(SmallInteger)
    construction_age_band: Mapped[str | None] = mapped_column(Text)
    tenure: Mapped[str | None] = mapped_column(Text)

    # Energy costs
    lighting_cost_current: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    lighting_cost_potential: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    heating_cost_current: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    heating_cost_potential: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    hot_water_cost_current: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    hot_water_cost_potential: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))

    # Building systems
    energy_tariff: Mapped[str | None] = mapped_column(Text)
    mains_gas_flag: Mapped[str | None] = mapped_column(Text)
    mainheat_description: Mapped[str | None] = mapped_column(Text)
    mainheat_energy_eff: Mapped[str | None] = mapped_column(Text)
    mainheat_env_eff: Mapped[str | None] = mapped_column(Text)
    hotwater_description: Mapped[str | None] = mapped_column(Text)
    hot_water_energy_eff: Mapped[str | None] = mapped_column(Text)
    hot_water_env_eff: Mapped[str | None] = mapped_column(Text)
    walls_description: Mapped[str | None] = mapped_column(Text)
    walls_energy_eff: Mapped[str | None] = mapped_column(Text)
    walls_env_eff: Mapped[str | None] = mapped_column(Text)
    roof_description: Mapped[str | None] = mapped_column(Text)
    roof_energy_eff: Mapped[str | None] = mapped_column(Text)
    roof_env_eff: Mapped[str | None] = mapped_column(Text)
    windows_energy_eff: Mapped[str | None] = mapped_column(Text)
    windows_env_eff: Mapped[str | None] = mapped_column(Text)
    secondheat_description: Mapped[str | None] = mapped_column(Text)
    lighting_energy_eff: Mapped[str | None] = mapped_column(Text)
    lighting_env_eff: Mapped[str | None] = mapped_column(Text)

    # Glazing & lighting
    multi_glaze_proportion: Mapped[str | None] = mapped_column(Text)
    glazed_type: Mapped[str | None] = mapped_column(Text)
    glazed_area: Mapped[str | None] = mapped_column(Text)
    low_energy_lighting: Mapped[int | None] = mapped_column(SmallInteger)
    fixed_lighting_outlets_count: Mapped[int | None] = mapped_column(SmallInteger)
    low_energy_fixed_light_count: Mapped[int | None] = mapped_column(SmallInteger)

    # Solar & ventilation
    solar_water_heating_flag: Mapped[str | None] = mapped_column(Text)
    mechanical_ventilation: Mapped[str | None] = mapped_column(Text)

    # Administrative
    local_authority: Mapped[str | None] = mapped_column(Text)
    local_authority_label: Mapped[str | None] = mapped_column(Text)
    constituency: Mapped[str | None] = mapped_column(Text)
    constituency_label: Mapped[str | None] = mapped_column(Text)
    county: Mapped[str | None] = mapped_column(Text)

    # Dates
    inspection_date: Mapped[date | None] = mapped_column(Date)
    lodgement_date: Mapped[date | None] = mapped_column(Date)
    lodgement_datetime: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    transaction_type: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    property: Mapped["Property | None"] = relationship(back_populates="epc_certificates")  # noqa: F821
