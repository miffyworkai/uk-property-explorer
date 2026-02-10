"use client";

import { useQuery } from "@tanstack/react-query";
import { boundaryApi } from "@/lib/api";

export function useBoundaryAtPoint(
  lat: number | null,
  lng: number | null,
  types?: string,
) {
  return useQuery({
    queryKey: ["boundaries-at-point", lat, lng, types],
    queryFn: () => boundaryApi.atPoint(lat!, lng!, types),
    enabled: lat !== null && lng !== null,
  });
}

export function useBoundarySearch(
  params: Record<string, string | number | undefined>,
) {
  return useQuery({
    queryKey: ["boundaries", params],
    queryFn: () => boundaryApi.search(params),
    enabled: Object.values(params).some((v) => v !== undefined && v !== ""),
    staleTime: 30 * 1000,
  });
}
