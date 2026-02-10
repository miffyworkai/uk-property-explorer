"use client";

import { useQuery } from "@tanstack/react-query";
import { epcApi, propertyApi } from "@/lib/api";

export function useEpcDetail(lmkKey: string | null) {
  return useQuery({
    queryKey: ["epc", lmkKey],
    queryFn: () => epcApi.getDetail(lmkKey!),
    enabled: !!lmkKey,
  });
}

export function usePropertyEpc(propertyId: number | null) {
  return useQuery({
    queryKey: ["property-epc", propertyId],
    queryFn: () => propertyApi.getEpc(propertyId!),
    enabled: !!propertyId,
  });
}

export function useEpcSearch(params: Record<string, string | number | undefined>) {
  return useQuery({
    queryKey: ["epc-search", params],
    queryFn: () => epcApi.search(params),
    enabled: Object.values(params).some((v) => v !== undefined && v !== ""),
  });
}

export function useEpcAreaStats(params: Record<string, string | number | undefined>) {
  return useQuery({
    queryKey: ["epc-stats", params],
    queryFn: () => epcApi.getStats(params),
    enabled: Object.values(params).some((v) => v !== undefined && v !== ""),
  });
}
