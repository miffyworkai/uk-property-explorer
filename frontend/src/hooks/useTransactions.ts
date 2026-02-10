"use client";

import { useQuery } from "@tanstack/react-query";
import { propertyApi, transactionApi } from "@/lib/api";

export function useTransactionHistory(propertyId: number | null) {
  return useQuery({
    queryKey: ["transactions", propertyId],
    queryFn: () => propertyApi.getTransactions(propertyId!),
    enabled: !!propertyId,
  });
}

export function usePriceTrend(params: Record<string, string | number | undefined>) {
  return useQuery({
    queryKey: ["price-trend", params],
    queryFn: () => transactionApi.getPriceTrend(params),
    enabled: Object.values(params).some((v) => v !== undefined),
  });
}
