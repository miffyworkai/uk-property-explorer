"use client";

import { useState, useCallback } from "react";
import { useQuery } from "@tanstack/react-query";
import { SearchBar } from "@/components/search/SearchBar";
import { censusApi } from "@/lib/api";
import { useCensusCategories, useCensusCompare } from "@/hooks/useCensus";
import { CensusMetricResponse, CensusAreaProfile } from "@/lib/types";
import { X, Plus, BarChart3 } from "lucide-react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Cell,
  CartesianGrid,
} from "recharts";

const AREA_COLORS = ["#2563eb", "#8b5cf6", "#ec4899", "#f59e0b", "#10b981"];

interface SelectedArea {
  code: string;
  name: string;
}

export default function ComparePage() {
  const [areas, setAreas] = useState<SelectedArea[]>([]);
  const [selectedCategory, setSelectedCategory] = useState<string>("");
  const [selectedMetric, setSelectedMetric] = useState<string>("");

  const { data: categories } = useCensusCategories();

  // Fetch area profiles for each selected area
  const areaProfiles = useQuery({
    queryKey: ["compare-profiles", areas.map((a) => a.code)],
    queryFn: async () => {
      const profiles = await Promise.all(
        areas.map((area) => censusApi.getAreaProfile(area.code)),
      );
      return profiles;
    },
    enabled: areas.length >= 2,
  });

  const addArea = useCallback(
    (code: string, name: string) => {
      if (areas.length >= 5) return;
      if (areas.some((a) => a.code === code)) return;
      setAreas((prev) => [...prev, { code, name }]);
    },
    [areas],
  );

  const removeArea = useCallback((code: string) => {
    setAreas((prev) => prev.filter((a) => a.code !== code));
  }, []);

  // Get metrics for the selected category
  const categoryMetrics =
    categories?.find((c) => c.category === selectedCategory)?.metrics || [];

  // Build comparison data for the selected metric
  const comparisonData = (() => {
    if (!areaProfiles.data || !selectedMetric) return [];

    return areaProfiles.data
      .map((profile, i) => {
        const metric = profile.metrics.find(
          (m) => m.metric_name === selectedMetric,
        );
        return {
          area: areas[i]?.name || profile.area_code,
          value: metric?.value ?? null,
          unit: metric?.unit || "",
          color: AREA_COLORS[i % AREA_COLORS.length],
        };
      })
      .filter((d) => d.value !== null);
  })();

  // Build comparison table data - all metrics for all areas
  const tableData = (() => {
    if (!areaProfiles.data) return [];

    const metricsMap = new Map<
      string,
      { metric: string; category: string; unit: string; values: (number | null)[] }
    >();

    areaProfiles.data.forEach((profile, areaIdx) => {
      profile.metrics.forEach((m) => {
        const key = m.metric_name;
        if (!metricsMap.has(key)) {
          metricsMap.set(key, {
            metric: m.metric_name,
            category: m.category,
            unit: m.unit || "",
            values: new Array(areas.length).fill(null),
          });
        }
        metricsMap.get(key)!.values[areaIdx] = m.value;
      });
    });

    return Array.from(metricsMap.values()).sort((a, b) =>
      a.category.localeCompare(b.category) || a.metric.localeCompare(b.metric),
    );
  })();

  const filteredTableData = selectedCategory
    ? tableData.filter((d) => d.category === selectedCategory)
    : tableData;

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <h1 className="text-2xl font-bold text-gray-900 mb-2">Compare Areas</h1>
      <p className="text-gray-500 mb-6">
        Select up to 5 areas to compare census metrics side by side.
      </p>

      {/* Area selector */}
      <div className="bg-white border border-gray-200 rounded-xl p-4 mb-6">
        <div className="flex items-center gap-3 flex-wrap mb-3">
          {areas.map((area, i) => (
            <span
              key={area.code}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-sm font-medium text-white"
              style={{ backgroundColor: AREA_COLORS[i % AREA_COLORS.length] }}
            >
              {area.name}
              <button
                onClick={() => removeArea(area.code)}
                className="hover:bg-white/20 rounded-full p-0.5"
              >
                <X className="w-3.5 h-3.5" />
              </button>
            </span>
          ))}
          {areas.length === 0 && (
            <span className="text-sm text-gray-400">
              No areas selected. Use the search below to add areas.
            </span>
          )}
        </div>
        {areas.length < 5 && (
          <SearchBar
            placeholder="Search for an area to add..."
            size="sm"
            onResultSelect={(result) => {
              if (result.type === "area" || result.type === "postcode") {
                addArea(result.id, result.label);
              }
            }}
          />
        )}
      </div>

      {areas.length < 2 && (
        <div className="text-center py-16 text-gray-400 border-2 border-dashed border-gray-200 rounded-xl">
          <Plus className="w-8 h-8 mx-auto mb-2" />
          <p>Add at least 2 areas to begin comparing.</p>
          <p className="text-sm mt-1">
            Compare education, employment, health, infrastructure, and more.
          </p>
        </div>
      )}

      {areas.length >= 2 && (
        <>
          {/* Category and metric selector */}
          <div className="flex flex-wrap items-center gap-3 mb-6">
            <select
              value={selectedCategory}
              onChange={(e) => {
                setSelectedCategory(e.target.value);
                setSelectedMetric("");
              }}
              className="text-sm border border-gray-200 rounded-lg px-3 py-2 bg-white text-gray-700"
            >
              <option value="">All categories</option>
              {categories?.map((c) => (
                <option key={c.category} value={c.category}>
                  {c.category}
                </option>
              ))}
            </select>

            {selectedCategory && categoryMetrics.length > 0 && (
              <select
                value={selectedMetric}
                onChange={(e) => setSelectedMetric(e.target.value)}
                className="text-sm border border-gray-200 rounded-lg px-3 py-2 bg-white text-gray-700"
              >
                <option value="">Select a metric to chart</option>
                {categoryMetrics.map((m) => (
                  <option key={m} value={m}>
                    {m}
                  </option>
                ))}
              </select>
            )}
          </div>

          {/* Chart */}
          {selectedMetric && comparisonData.length > 0 && (
            <div className="bg-white border border-gray-200 rounded-xl p-6 mb-6">
              <div className="flex items-center gap-2 mb-4">
                <BarChart3 className="w-5 h-5 text-gray-400" />
                <h2 className="text-lg font-semibold text-gray-900">
                  {selectedMetric}
                </h2>
              </div>
              <div className="h-[250px]">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={comparisonData}
                    margin={{ top: 5, right: 5, bottom: 5, left: 5 }}
                  >
                    <CartesianGrid
                      strokeDasharray="3 3"
                      vertical={false}
                      stroke="#f0f0f0"
                    />
                    <XAxis
                      dataKey="area"
                      tick={{ fontSize: 11 }}
                      tickLine={false}
                      axisLine={false}
                    />
                    <YAxis
                      tick={{ fontSize: 11, fill: "#9ca3af" }}
                      tickLine={false}
                      axisLine={false}
                      width={60}
                    />
                    <Tooltip
                      formatter={(value) => [
                        `${value}${comparisonData[0]?.unit === "percent" ? "%" : ""}`,
                        selectedMetric,
                      ]}
                      contentStyle={{
                        borderRadius: "8px",
                        border: "1px solid #e5e7eb",
                      }}
                    />
                    <Bar dataKey="value" radius={[4, 4, 0, 0]} maxBarSize={60}>
                      {comparisonData.map((entry, index) => (
                        <Cell key={index} fill={entry.color} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          )}

          {/* Comparison Table */}
          {areaProfiles.isLoading && (
            <div className="text-center py-8 text-gray-500">
              Loading area data...
            </div>
          )}

          {filteredTableData.length > 0 && (
            <div className="bg-white border border-gray-200 rounded-xl overflow-hidden">
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="bg-gray-50 border-b border-gray-200">
                      <th className="text-left px-4 py-3 font-medium text-gray-500 w-48">
                        Metric
                      </th>
                      {areas.map((area, i) => (
                        <th
                          key={area.code}
                          className="text-right px-4 py-3 font-medium min-w-[120px]"
                          style={{
                            color: AREA_COLORS[i % AREA_COLORS.length],
                          }}
                        >
                          {area.name}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {filteredTableData.map((row, idx) => {
                      const maxVal = Math.max(
                        ...(row.values.filter((v) => v !== null) as number[]),
                      );
                      return (
                        <tr
                          key={row.metric}
                          className={`border-b border-gray-100 hover:bg-gray-50 ${
                            idx > 0 &&
                            filteredTableData[idx - 1].category !== row.category
                              ? "border-t-2 border-t-gray-200"
                              : ""
                          }`}
                        >
                          <td className="px-4 py-2.5">
                            <p className="text-gray-900 font-medium text-xs">
                              {row.metric}
                            </p>
                            <p className="text-gray-400 text-xs">
                              {row.category}
                            </p>
                          </td>
                          {row.values.map((val, i) => (
                            <td
                              key={i}
                              className={`text-right px-4 py-2.5 tabular-nums ${
                                val === maxVal
                                  ? "font-semibold text-gray-900"
                                  : "text-gray-600"
                              }`}
                            >
                              {val !== null
                                ? `${val}${row.unit === "percent" ? "%" : ""}`
                                : "-"}
                            </td>
                          ))}
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
}
