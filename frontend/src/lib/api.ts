const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function fetchApi<T>(path: string, params?: Record<string, string | number | undefined>): Promise<T> {
  const url = new URL(`${API_URL}${path}`);
  if (params) {
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== null && value !== "") {
        url.searchParams.set(key, String(value));
      }
    });
  }

  const res = await fetch(url.toString());
  if (!res.ok) {
    const body = await res.json().catch(() => ({ detail: res.statusText }));
    throw new ApiError(res.status, body.detail || res.statusText);
  }
  return res.json();
}

// Postcodes
export const postcodeApi = {
  lookup: (postcode: string) =>
    fetchApi<import("./types").PostcodeResponse>(`/api/v1/postcodes/lookup/${encodeURIComponent(postcode)}`),

  autocomplete: (q: string, limit = 10) =>
    fetchApi<import("./types").PostcodeSuggestion[]>("/api/v1/postcodes/autocomplete", { q, limit }),
};

// Properties
export const propertyApi = {
  search: (params: Record<string, string | number | undefined>) =>
    fetchApi<import("./types").PaginatedResponse<import("./types").PropertySummary>>("/api/v1/properties/search", params),

  getDetail: (id: number) =>
    fetchApi<import("./types").PropertyDetail>(`/api/v1/properties/${id}`),

  getMapPoints: (params: { min_lat: number; min_lng: number; max_lat: number; max_lng: number; property_type?: string }) =>
    fetchApi<import("./types").PropertyMapPoint[]>("/api/v1/properties/map", params as Record<string, string | number | undefined>),

  getTransactions: (id: number) =>
    fetchApi<import("./types").TransactionHistory>(`/api/v1/properties/${id}/transactions`),

  getEpc: (id: number) =>
    fetchApi<import("./types").EPCSummary[]>(`/api/v1/properties/${id}/epc`),
};

// Transactions
export const transactionApi = {
  getPriceTrend: (params: Record<string, string | number | undefined>) =>
    fetchApi<import("./types").PriceTrendPoint[]>("/api/v1/transactions/price-trend", params),

  getStats: (params: Record<string, string | number | undefined>) =>
    fetchApi<import("./types").AreaTransactionStats>("/api/v1/transactions/stats", params),
};

// EPC
export const epcApi = {
  search: (params: Record<string, string | number | undefined>) =>
    fetchApi<import("./types").PaginatedResponse<import("./types").EPCSummary>>("/api/v1/epc/search", params),

  getDetail: (lmkKey: string) =>
    fetchApi<import("./types").EPCDetail>(`/api/v1/epc/${encodeURIComponent(lmkKey)}`),

  getStats: (params: Record<string, string | number | undefined>) =>
    fetchApi<import("./types").EPCAreaStats>("/api/v1/epc/stats", params),
};

// Boundaries
export const boundaryApi = {
  search: (params: Record<string, string | number | undefined>) =>
    fetchApi<import("./types").BoundaryGeoJSON>("/api/v1/boundaries/", params),

  atPoint: (lat: number, lng: number, types?: string) =>
    fetchApi<import("./types").BoundaryResponse[]>("/api/v1/boundaries/at-point", { lat, lng, types }),
};

// Census
export const censusApi = {
  getMetrics: (params: Record<string, string | number | undefined>) =>
    fetchApi<import("./types").CensusMetricResponse[]>("/api/v1/census/metrics", params),

  getAreaProfile: (areaCode: string) =>
    fetchApi<import("./types").CensusAreaProfile>("/api/v1/census/area-profile", { area_code: areaCode }),

  getCategories: () =>
    fetchApi<import("./types").CensusCategory[]>("/api/v1/census/categories"),

  compare: (areaCodes: string, metricName: string) =>
    fetchApi<import("./types").CensusMetricResponse[]>("/api/v1/census/compare", { area_codes: areaCodes, metric_name: metricName }),
};

// Unified Search
export const searchApi = {
  search: (q: string, type?: string, limit = 10) =>
    fetchApi<import("./types").SearchResult[]>("/api/v1/search/", { q, type, limit }),
};
