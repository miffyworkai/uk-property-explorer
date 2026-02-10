from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class EPCSummary(BaseModel):
    id: int
    lmk_key: str
    property_id: int | None = None
    address1: str | None = None
    postcode: str | None = None
    current_energy_rating: str | None = None
    potential_energy_rating: str | None = None
    current_energy_efficiency: int | None = None
    property_type: str | None = None
    built_form: str | None = None
    total_floor_area: float | None = None
    construction_age_band: str | None = None
    tenure: str | None = None
    inspection_date: date | None = None


class EPCDetail(BaseModel):
    id: int
    lmk_key: str
    property_id: int | None = None
    address1: str | None = None
    address2: str | None = None
    address3: str | None = None
    postcode: str | None = None
    posttown: str | None = None
    current_energy_rating: str | None = None
    potential_energy_rating: str | None = None
    current_energy_efficiency: int | None = None
    potential_energy_efficiency: int | None = None
    environment_impact_current: int | None = None
    environment_impact_potential: int | None = None
    energy_consumption_current: float | None = None
    energy_consumption_potential: float | None = None
    co2_emissions_current: float | None = None
    co2_emissions_potential: float | None = None
    property_type: str | None = None
    built_form: str | None = None
    total_floor_area: float | None = None
    construction_age_band: str | None = None
    tenure: str | None = None
    number_habitable_rooms: int | None = None
    extension_count: int | None = None
    heating_cost_current: float | None = None
    heating_cost_potential: float | None = None
    hot_water_cost_current: float | None = None
    hot_water_cost_potential: float | None = None
    lighting_cost_current: float | None = None
    lighting_cost_potential: float | None = None
    mainheat_description: str | None = None
    mainheat_energy_eff: str | None = None
    hotwater_description: str | None = None
    walls_description: str | None = None
    walls_energy_eff: str | None = None
    roof_description: str | None = None
    roof_energy_eff: str | None = None
    windows_energy_eff: str | None = None
    mains_gas_flag: str | None = None
    solar_water_heating_flag: str | None = None
    inspection_date: date | None = None
    lodgement_date: date | None = None


class EPCAreaStats(BaseModel):
    total_certificates: int
    rating_distribution: dict[str, int]
    avg_efficiency: float | None = None
    avg_floor_area: float | None = None
