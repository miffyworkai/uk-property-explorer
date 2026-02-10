"use client";

import { use } from "react";
import { usePropertyDetail } from "@/hooks/useProperties";
import { useTransactionHistory, usePriceTrend } from "@/hooks/useTransactions";
import { usePropertyEpc } from "@/hooks/useEpc";
import { EPCBadge } from "@/components/property/EPCBadge";
import { TransactionTimeline } from "@/components/charts/TransactionTimeline";
import { PriceTrendChart } from "@/components/charts/PriceTrendChart";
import { PropertyDetailSkeleton } from "@/components/ui/Skeleton";
import {
  PROPERTY_TYPE_LABELS,
  TENURE_LABELS,
  EPC_RATING_COLORS,
} from "@/lib/constants";
import { formatPrice, formatDate, formatArea } from "@/lib/formatters";
import {
  ArrowLeft,
  MapPin,
  Calendar,
  TrendingUp,
  TrendingDown,
  Zap,
  Home,
  Ruler,
  Flame,
} from "lucide-react";
import Link from "next/link";

export default function PropertyDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = use(params);
  const propertyId = parseInt(id);
  const { data: property, isLoading } = usePropertyDetail(propertyId);
  const { data: history } = useTransactionHistory(propertyId);
  const { data: epcCerts } = usePropertyEpc(propertyId);
  const { data: priceTrend } = usePriceTrend({
    postcode: property?.postcode?.replace(/\s+/g, "").slice(0, -3) || undefined,
    year_from: 2015,
  });

  if (isLoading) {
    return <PropertyDetailSkeleton />;
  }

  if (!property) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-8 text-gray-500">
        Property not found.
      </div>
    );
  }

  const latestEpc = epcCerts?.[0];
  const isPositiveReturn =
    history?.annualized_return && history.annualized_return > 0;

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      <Link
        href="/properties"
        className="inline-flex items-center gap-1 text-sm text-blue-600 hover:text-blue-800 mb-6"
      >
        <ArrowLeft className="w-4 h-4" />
        Back to search
      </Link>

      {/* Property Header */}
      <div className="bg-white border border-gray-200 rounded-xl p-6 mb-6">
        <div className="flex items-start justify-between gap-4">
          <div>
            <h1 className="text-xl font-bold text-gray-900">
              {property.full_address}
            </h1>
            <div className="flex items-center gap-3 mt-2 flex-wrap">
              {property.postcode && (
                <span className="inline-flex items-center gap-1 text-sm text-gray-500">
                  <MapPin className="w-3.5 h-3.5" />
                  {property.postcode}
                </span>
              )}
              {property.property_type && (
                <span className="text-sm bg-gray-100 text-gray-600 px-2 py-0.5 rounded">
                  {PROPERTY_TYPE_LABELS[property.property_type] ||
                    property.property_type}
                </span>
              )}
              {property.uprn && (
                <span className="text-xs text-gray-400">
                  UPRN: {property.uprn}
                </span>
              )}
            </div>
          </div>
          {property.epc_rating && (
            <EPCBadge rating={property.epc_rating} size="lg" />
          )}
        </div>

        {/* Key metrics */}
        <div className="mt-6 grid grid-cols-2 sm:grid-cols-4 gap-4">
          {property.latest_price && (
            <div>
              <p className="text-xs text-gray-500 uppercase tracking-wide">
                Latest Price
              </p>
              <p className="text-lg font-semibold text-gray-900">
                {formatPrice(property.latest_price)}
              </p>
            </div>
          )}
          {property.latest_transaction_date && (
            <div>
              <p className="text-xs text-gray-500 uppercase tracking-wide">
                Last Sold
              </p>
              <p className="text-lg font-semibold text-gray-900">
                {formatDate(property.latest_transaction_date)}
              </p>
            </div>
          )}
          <div>
            <p className="text-xs text-gray-500 uppercase tracking-wide">
              Transactions
            </p>
            <p className="text-lg font-semibold text-gray-900">
              {property.transaction_count}
            </p>
          </div>
          {history?.annualized_return && (
            <div>
              <p className="text-xs text-gray-500 uppercase tracking-wide">
                Annualized Return
              </p>
              <p
                className={`text-lg font-semibold flex items-center gap-1 ${
                  isPositiveReturn ? "text-green-600" : "text-red-600"
                }`}
              >
                {isPositiveReturn ? (
                  <TrendingUp className="w-4 h-4" />
                ) : (
                  <TrendingDown className="w-4 h-4" />
                )}
                {history.annualized_return}%
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Transaction History with Chart */}
      {history && history.transactions.length > 0 && (
        <div className="bg-white border border-gray-200 rounded-xl p-6 mb-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">
            Transaction History
          </h2>

          {history.transactions.length > 1 && (
            <div className="mb-6">
              <TransactionTimeline transactions={history.transactions} />
            </div>
          )}

          {history.price_change_pct !== null && (
            <div className="flex items-center gap-4 mb-4 text-sm">
              {history.price_change !== null && (
                <span
                  className={`font-medium ${
                    history.price_change >= 0
                      ? "text-green-700"
                      : "text-red-700"
                  }`}
                >
                  {history.price_change >= 0 ? "+" : ""}
                  {formatPrice(history.price_change)} total change
                </span>
              )}
              <span className="text-gray-500">
                ({history.price_change_pct}%)
              </span>
            </div>
          )}

          <div className="space-y-2">
            {history.transactions.map((tx, i) => {
              const prevTx = history.transactions[i + 1];
              const priceChange =
                prevTx && tx.price && prevTx.price
                  ? ((tx.price - prevTx.price) / prevTx.price) * 100
                  : null;

              return (
                <div
                  key={tx.id}
                  className="flex items-center justify-between py-2.5 border-b border-gray-100 last:border-0"
                >
                  <div className="flex items-center gap-3">
                    <Calendar className="w-4 h-4 text-gray-400" />
                    <span className="text-sm text-gray-600">
                      {formatDate(tx.date_of_transfer)}
                    </span>
                    {tx.duration && (
                      <span className="text-xs bg-gray-100 text-gray-500 px-1.5 py-0.5 rounded">
                        {TENURE_LABELS[tx.duration] || tx.duration}
                      </span>
                    )}
                    {tx.old_new === "Y" && (
                      <span className="text-xs bg-green-50 text-green-700 px-1.5 py-0.5 rounded">
                        New Build
                      </span>
                    )}
                  </div>
                  <div className="flex items-center gap-3">
                    {priceChange !== null && (
                      <span
                        className={`text-xs ${
                          priceChange >= 0 ? "text-green-600" : "text-red-600"
                        }`}
                      >
                        {priceChange >= 0 ? "+" : ""}
                        {priceChange.toFixed(1)}%
                      </span>
                    )}
                    <span className="font-semibold text-gray-900">
                      {formatPrice(tx.price)}
                    </span>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* EPC Summary */}
      {latestEpc && (
        <div className="bg-white border border-gray-200 rounded-xl p-6 mb-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">
            Energy Performance Certificate
          </h2>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
            <div className="flex items-center gap-2">
              <Zap className="w-4 h-4 text-yellow-500" />
              <div>
                <p className="text-xs text-gray-500">Current Rating</p>
                <div className="flex items-center gap-2">
                  <EPCBadge
                    rating={latestEpc.current_energy_rating || "?"}
                    size="sm"
                  />
                  {latestEpc.current_energy_efficiency && (
                    <span className="text-sm text-gray-600">
                      ({latestEpc.current_energy_efficiency})
                    </span>
                  )}
                </div>
              </div>
            </div>
            {latestEpc.potential_energy_rating && (
              <div className="flex items-center gap-2">
                <TrendingUp className="w-4 h-4 text-green-500" />
                <div>
                  <p className="text-xs text-gray-500">Potential</p>
                  <EPCBadge
                    rating={latestEpc.potential_energy_rating}
                    size="sm"
                  />
                </div>
              </div>
            )}
            {latestEpc.total_floor_area && (
              <div className="flex items-center gap-2">
                <Ruler className="w-4 h-4 text-gray-400" />
                <div>
                  <p className="text-xs text-gray-500">Floor Area</p>
                  <p className="text-sm font-medium">
                    {formatArea(latestEpc.total_floor_area)}
                  </p>
                </div>
              </div>
            )}
            {latestEpc.construction_age_band && (
              <div className="flex items-center gap-2">
                <Home className="w-4 h-4 text-gray-400" />
                <div>
                  <p className="text-xs text-gray-500">Age Band</p>
                  <p className="text-sm font-medium">
                    {latestEpc.construction_age_band}
                  </p>
                </div>
              </div>
            )}
          </div>
          {latestEpc.inspection_date && (
            <p className="text-xs text-gray-400 mt-4">
              Certificate date: {formatDate(latestEpc.inspection_date)}
            </p>
          )}
        </div>
      )}

      {/* Area Price Trend */}
      {priceTrend && priceTrend.length > 0 && (
        <div className="bg-white border border-gray-200 rounded-xl p-6 mb-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-1">
            Area Price Trend
          </h2>
          <p className="text-sm text-gray-500 mb-4">
            Average and median prices in the{" "}
            {property.postcode?.replace(/\s+/g, "").slice(0, -3)} area
          </p>
          <PriceTrendChart data={priceTrend} />
        </div>
      )}
    </div>
  );
}
