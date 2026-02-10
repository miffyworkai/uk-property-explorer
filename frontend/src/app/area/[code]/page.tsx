"use client";

import { use, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { censusApi, transactionApi, epcApi } from "@/lib/api";
import { PriceTrendChart } from "@/components/charts/PriceTrendChart";
import { EPCDistributionChart } from "@/components/charts/EPCDistributionChart";
import { Skeleton } from "@/components/ui/Skeleton";
import { useBoundaryAtPoint } from "@/hooks/useBoundaries";
import { formatPrice } from "@/lib/formatters";
import {
  ArrowLeft,
  GraduationCap,
  Briefcase,
  Banknote,
  Heart,
  Wifi,
  Home,
  MapPin,
  TrendingUp,
  Zap,
} from "lucide-react";
import Link from "next/link";

const CATEGORY_ICONS: Record<string, typeof GraduationCap> = {
  Education: GraduationCap,
  Economic: Briefcase,
  Affluence: Banknote,
  "Health and Wellbeing": Heart,
  "Infrastructure and Connectivity": Wifi,
  "Housing and Development": Home,
};

const CATEGORY_COLORS: Record<string, string> = {
  Education: "bg-blue-50 border-blue-200",
  Economic: "bg-purple-50 border-purple-200",
  Affluence: "bg-amber-50 border-amber-200",
  "Health and Wellbeing": "bg-rose-50 border-rose-200",
  "Infrastructure and Connectivity": "bg-cyan-50 border-cyan-200",
  "Housing and Development": "bg-green-50 border-green-200",
};

function formatMetricValue(value: number | null, unit: string | null): string {
  if (value === null) return "N/A";
  if (unit === "percent") return `${value.toFixed(1)}%`;
  if (unit === "gbp") return formatPrice(value);
  if (unit === "years") return `${value.toFixed(1)} years`;
  return value.toLocaleString();
}

export default function AreaProfilePage({
  params,
}: {
  params: Promise<{ code: string }>;
}) {
  const { code } = use(params);
  const [activeCategory, setActiveCategory] = useState<string | null>(null);

  const { data: profile, isLoading } = useQuery({
    queryKey: ["area-profile", code],
    queryFn: () => censusApi.getAreaProfile(code),
  });

  // Fetch transaction stats for the area
  const { data: txStats } = useQuery({
    queryKey: ["area-tx-stats", code],
    queryFn: () => transactionApi.getStats({ district: code }),
    enabled: !!code,
  });

  // Fetch EPC stats
  const { data: epcStats } = useQuery({
    queryKey: ["area-epc-stats", code],
    queryFn: () => epcApi.getStats({ district: code }),
    enabled: !!code,
  });

  // Fetch price trends
  const { data: priceTrend } = useQuery({
    queryKey: ["area-price-trend", code],
    queryFn: () =>
      transactionApi.getPriceTrend({ district: code, year_from: 2015 }),
    enabled: !!code,
  });

  if (isLoading) {
    return (
      <div className="max-w-5xl mx-auto px-4 py-8 space-y-6">
        <Skeleton className="h-8 w-48" />
        <Skeleton className="h-4 w-32" />
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
          {Array.from({ length: 4 }).map((_, i) => (
            <Skeleton key={i} className="h-24 rounded-xl" />
          ))}
        </div>
      </div>
    );
  }

  if (!profile) {
    return (
      <div className="max-w-5xl mx-auto px-4 py-8 text-gray-500">
        Area not found.
      </div>
    );
  }

  const grouped = profile.metrics.reduce(
    (acc, metric) => {
      if (!acc[metric.category]) acc[metric.category] = [];
      acc[metric.category].push(metric);
      return acc;
    },
    {} as Record<string, typeof profile.metrics>,
  );

  const categories = Object.keys(grouped);
  const filteredCategories = activeCategory
    ? { [activeCategory]: grouped[activeCategory] }
    : grouped;

  return (
    <div className="max-w-5xl mx-auto px-4 py-8">
      <Link
        href="/"
        className="inline-flex items-center gap-1 text-sm text-blue-600 hover:text-blue-800 mb-6"
      >
        <ArrowLeft className="w-4 h-4" />
        Back
      </Link>

      {/* Header */}
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">{profile.area_name}</h1>
        <div className="flex items-center gap-2 mt-1">
          <MapPin className="w-3.5 h-3.5 text-gray-400" />
          <span className="text-sm text-gray-500">{profile.area_code}</span>
        </div>
      </div>

      {/* Summary cards */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-8">
        {txStats?.avg_price && (
          <div className="bg-white border border-gray-200 rounded-xl p-4">
            <div className="flex items-center gap-2 mb-2">
              <TrendingUp className="w-4 h-4 text-blue-500" />
              <p className="text-xs text-gray-500 uppercase tracking-wide">
                Avg Price
              </p>
            </div>
            <p className="text-lg font-semibold text-gray-900">
              {formatPrice(txStats.avg_price)}
            </p>
            <p className="text-xs text-gray-400">
              {txStats.total_transactions.toLocaleString()} transactions
            </p>
          </div>
        )}
        {epcStats?.avg_efficiency && (
          <div className="bg-white border border-gray-200 rounded-xl p-4">
            <div className="flex items-center gap-2 mb-2">
              <Zap className="w-4 h-4 text-yellow-500" />
              <p className="text-xs text-gray-500 uppercase tracking-wide">
                Avg EPC Score
              </p>
            </div>
            <p className="text-lg font-semibold text-gray-900">
              {Math.round(epcStats.avg_efficiency)}
            </p>
            <p className="text-xs text-gray-400">
              {epcStats.total_certificates.toLocaleString()} certificates
            </p>
          </div>
        )}
        {epcStats?.avg_floor_area && (
          <div className="bg-white border border-gray-200 rounded-xl p-4">
            <div className="flex items-center gap-2 mb-2">
              <Home className="w-4 h-4 text-gray-400" />
              <p className="text-xs text-gray-500 uppercase tracking-wide">
                Avg Floor Area
              </p>
            </div>
            <p className="text-lg font-semibold text-gray-900">
              {Math.round(epcStats.avg_floor_area)} m²
            </p>
          </div>
        )}
        <div className="bg-white border border-gray-200 rounded-xl p-4">
          <div className="flex items-center gap-2 mb-2">
            <GraduationCap className="w-4 h-4 text-purple-500" />
            <p className="text-xs text-gray-500 uppercase tracking-wide">
              Metrics
            </p>
          </div>
          <p className="text-lg font-semibold text-gray-900">
            {profile.metrics.length}
          </p>
          <p className="text-xs text-gray-400">
            across {categories.length} categories
          </p>
        </div>
      </div>

      {/* Price Trend & EPC Distribution */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        {priceTrend && priceTrend.length > 0 && (
          <div className="bg-white border border-gray-200 rounded-xl p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">
              Price Trend
            </h2>
            <PriceTrendChart data={priceTrend} height={220} />
          </div>
        )}
        {epcStats?.rating_distribution &&
          Object.keys(epcStats.rating_distribution).length > 0 && (
            <div className="bg-white border border-gray-200 rounded-xl p-6">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">
                EPC Rating Distribution
              </h2>
              <EPCDistributionChart
                distribution={epcStats.rating_distribution}
                height={220}
              />
            </div>
          )}
      </div>

      {/* Category tabs */}
      <div className="flex flex-wrap gap-2 mb-6">
        <button
          onClick={() => setActiveCategory(null)}
          className={`px-3 py-1.5 rounded-full text-sm font-medium transition-colors ${
            activeCategory === null
              ? "bg-gray-900 text-white"
              : "bg-gray-100 text-gray-600 hover:bg-gray-200"
          }`}
        >
          All
        </button>
        {categories.map((cat) => {
          const Icon = CATEGORY_ICONS[cat] || GraduationCap;
          return (
            <button
              key={cat}
              onClick={() => setActiveCategory(cat)}
              className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-sm font-medium transition-colors ${
                activeCategory === cat
                  ? "bg-gray-900 text-white"
                  : "bg-gray-100 text-gray-600 hover:bg-gray-200"
              }`}
            >
              <Icon className="w-3.5 h-3.5" />
              {cat}
            </button>
          );
        })}
      </div>

      {/* Census metrics by category */}
      <div className="space-y-6">
        {Object.entries(filteredCategories).map(([category, metrics]) => {
          const colorClass =
            CATEGORY_COLORS[category] || "bg-gray-50 border-gray-200";
          const Icon = CATEGORY_ICONS[category] || GraduationCap;

          return (
            <div
              key={category}
              className={`border rounded-xl p-6 ${colorClass}`}
            >
              <div className="flex items-center gap-2 mb-4">
                <Icon className="w-5 h-5 text-gray-600" />
                <h2 className="text-lg font-semibold text-gray-900">
                  {category}
                </h2>
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
                {metrics.map((metric) => (
                  <div
                    key={metric.metric_name}
                    className="bg-white/80 backdrop-blur-sm p-3 rounded-lg border border-white"
                  >
                    <p className="text-xs text-gray-500 leading-snug">
                      {metric.metric_name}
                    </p>
                    <p className="text-lg font-semibold text-gray-900 mt-1">
                      {formatMetricValue(metric.value, metric.unit)}
                    </p>
                    <p className="text-xs text-gray-400 mt-0.5">
                      {metric.year}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          );
        })}
      </div>

      {/* Compare link */}
      <div className="mt-8 text-center">
        <Link
          href={`/compare?area=${code}`}
          className="inline-flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 text-sm font-medium"
        >
          Compare with other areas
        </Link>
      </div>
    </div>
  );
}
