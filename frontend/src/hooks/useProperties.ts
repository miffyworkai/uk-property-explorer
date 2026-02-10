"use client";

import { useQuery } from "@tanstack/react-query";
import { propertyApi } from "@/lib/api";

export function usePropertySearch(params: Record<string, string | number | undefined>) {
  return useQuery({
    queryKey: ["properties", params],
    queryFn: () => propertyApi.search(params),
    enabled: Object.values(params).some((v) => v !== undefined && v !== ""),
  });
}

export function usePropertyDetail(id: number | null) {
  return useQuery({
    queryKey: ["property", id],
    queryFn: () => propertyApi.getDetail(id!),
    enabled: !!id,
  });
}

export function usePropertyMapPoints(params: {
  min_lat: number;
  min_lng: number;
  max_lat: number;
  max_lng: number;
  property_type?: string;
} | null) {
  return useQuery({
    queryKey: ["property-map", params],
    queryFn: () => propertyApi.getMapPoints(params!),
    enabled: !!params,
    staleTime: 10 * 1000,
  });
}
