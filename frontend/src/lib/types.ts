// Common
export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

// Postcodes
export interface PostcodeResponse {
  postcode: string;
  postcode_display: string;
  lat: number;
  lng: number;
  easting: number | null;
  northing: number | null;
  country: string | null;
  region: string | null;
  county: string | null;
  district: string | null;
  ward: string | null;
  parish: string | null;
  constituency: string | null;
  lsoa_code: string | null;
  msoa_code: string | null;
  imd_decile: number | null;
  imd_rank: number | null;
}

export interface PostcodeSuggestion {
  postcode: string;
  postcode_display: string;
  district: string | null;
  county: string | null;
}

// Properties
export interface PropertySummary {
  id: number;
  full_address: string;
  property_type: string | null;
  postcode: string | null;
  town: string | null;
  district: string | null;
  county: string | null;
  lat: number | null;
  lng: number | null;
}

export interface PropertyDetail extends PropertySummary {
  uprn: string | null;
  paon: string | null;
  saon: string | null;
  street: string | null;
  locality: string | null;
  transaction_count: number;
  latest_price: number | null;
  latest_transaction_date: string | null;
  epc_rating: string | null;
}

export interface PropertyMapPoint {
  id: number;
  lat: number;
  lng: number;
  property_type: string | null;
  postcode: string | null;
  full_address: string;
}

// Transactions
export interface TransactionResponse {
  id: number;
  property_id: number;
  price: number;
  date_of_transfer: string;
  property_type: string | null;
  old_new: string | null;
  duration: string | null;
}

export interface TransactionHistory {
  transactions: TransactionResponse[];
  price_change: number | null;
  price_change_pct: number | null;
  annualized_return: number | null;
}

export interface PriceTrendPoint {
  year: number;
  quarter: number;
  avg_price: number;
  median_price: number;
  transaction_count: number;
  property_type: string | null;
}

export interface AreaTransactionStats {
  total_transactions: number;
  avg_price: number | null;
  median_price: number | null;
  min_price: number | null;
  max_price: number | null;
}

// EPC
export interface EPCSummary {
  id: number;
  lmk_key: string;
  property_id: number | null;
  address1: string | null;
  postcode: string | null;
  current_energy_rating: string | null;
  potential_energy_rating: string | null;
  current_energy_efficiency: number | null;
  property_type: string | null;
  built_form: string | null;
  total_floor_area: number | null;
  construction_age_band: string | null;
  tenure: string | null;
  inspection_date: string | null;
}

export interface EPCDetail extends EPCSummary {
  address2: string | null;
  address3: string | null;
  posttown: string | null;
  potential_energy_efficiency: number | null;
  co2_emissions_current: number | null;
  co2_emissions_potential: number | null;
  number_habitable_rooms: number | null;
  heating_cost_current: number | null;
  heating_cost_potential: number | null;
  hot_water_cost_current: number | null;
  hot_water_cost_potential: number | null;
  lighting_cost_current: number | null;
  lighting_cost_potential: number | null;
  mainheat_description: string | null;
  walls_description: string | null;
  roof_description: string | null;
  mains_gas_flag: string | null;
  solar_water_heating_flag: string | null;
  lodgement_date: string | null;
}

export interface EPCAreaStats {
  total_certificates: number;
  rating_distribution: Record<string, number>;
  avg_efficiency: number | null;
  avg_floor_area: number | null;
}

// Boundaries
export interface BoundaryResponse {
  id: number;
  code: string;
  name: string;
  boundary_type: string;
}

export interface BoundaryGeoJSON {
  type: "FeatureCollection";
  features: GeoJSON.Feature[];
}

// Census
export interface CensusMetricResponse {
  area_code: string;
  area_name: string;
  category: string;
  metric_name: string;
  year: number;
  value: number | null;
  unit: string | null;
}

export interface CensusCategory {
  category: string;
  metrics: string[];
}

export interface CensusAreaProfile {
  area_code: string;
  area_name: string;
  metrics: CensusMetricResponse[];
}

// Search
export interface SearchResult {
  type: "property" | "postcode" | "area";
  id: string;
  label: string;
  description: string | null;
  lat: number | null;
  lng: number | null;
}
