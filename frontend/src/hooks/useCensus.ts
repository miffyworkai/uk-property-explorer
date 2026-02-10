"use client";

import { useQuery } from "@tanstack/react-query";
import { censusApi } from "@/lib/api";

export function useCensusAreaProfile(areaCode: string | null) {
  return useQuery({
    queryKey: ["census-profile", areaCode],
    queryFn: () => censusApi.getAreaProfile(areaCode!),
    enabled: !!areaCode,
  });
}

export function useCensusCategories() {
  return useQuery({
    queryKey: ["census-categories"],
    queryFn: () => censusApi.getCategories(),
    staleTime: 5 * 60 * 1000,
  });
}

export function useCensusCompare(areaCodes: string[], metricName: string | null) {
  const codes = areaCodes.join(",");
  return useQuery({
    queryKey: ["census-compare", codes, metricName],
    queryFn: () => censusApi.compare(codes, metricName!),
    enabled: areaCodes.length >= 2 && !!metricName,
  });
}

export function useCensusMetrics(params: Record<string, string | number | undefined>) {
  return useQuery({
    queryKey: ["census-metrics", params],
    queryFn: () => censusApi.getMetrics(params),
    enabled: Object.values(params).some((v) => v !== undefined && v !== ""),
  });
}
