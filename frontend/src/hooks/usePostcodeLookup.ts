"use client";

import { useQuery } from "@tanstack/react-query";
import { postcodeApi } from "@/lib/api";

export function usePostcodeLookup(postcode: string | null) {
  return useQuery({
    queryKey: ["postcode", postcode],
    queryFn: () => postcodeApi.lookup(postcode!),
    enabled: !!postcode && postcode.length >= 5,
  });
}

export function usePostcodeAutocomplete(query: string) {
  return useQuery({
    queryKey: ["postcode-autocomplete", query],
    queryFn: () => postcodeApi.autocomplete(query),
    enabled: query.length >= 2,
    staleTime: 30 * 1000,
  });
}
