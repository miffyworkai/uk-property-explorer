"use client";

import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
  Legend,
} from "recharts";
import { PriceTrendPoint } from "@/lib/types";
import { formatPrice } from "@/lib/formatters";

interface PriceTrendChartProps {
  data: PriceTrendPoint[];
  height?: number;
}

export function PriceTrendChart({ data, height = 300 }: PriceTrendChartProps) {
  if (data.length === 0) {
    return (
      <div className="flex items-center justify-center h-[200px] text-gray-400 text-sm">
        No price trend data available
      </div>
    );
  }

  const chartData = data.map((d) => ({
    period: `${d.year} Q${d.quarter}`,
    avg_price: Math.round(d.avg_price),
    median_price: Math.round(d.median_price),
    transactions: d.transaction_count,
  }));

  return (
    <div style={{ width: "100%", height }}>
      <ResponsiveContainer width="100%" height="100%">
        <LineChart
          data={chartData}
          margin={{ top: 5, right: 10, bottom: 5, left: 10 }}
        >
          <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
          <XAxis
            dataKey="period"
            tick={{ fontSize: 10, fill: "#9ca3af" }}
            tickLine={false}
            axisLine={false}
            interval="preserveStartEnd"
          />
          <YAxis
            tickFormatter={(v) =>
              v >= 1_000_000
                ? `${(v / 1_000_000).toFixed(1)}M`
                : `${(v / 1000).toFixed(0)}k`
            }
            tick={{ fontSize: 11, fill: "#9ca3af" }}
            tickLine={false}
            axisLine={false}
            width={55}
          />
          <Tooltip
            formatter={(value, name) => [
              formatPrice(Number(value)),
              name === "avg_price" ? "Average" : "Median",
            ]}
            labelStyle={{ color: "#374151", fontWeight: 600, fontSize: 12 }}
            contentStyle={{
              borderRadius: "8px",
              border: "1px solid #e5e7eb",
              boxShadow: "0 2px 4px rgba(0,0,0,0.05)",
              fontSize: 13,
            }}
          />
          <Legend
            formatter={(value) =>
              value === "avg_price" ? "Average Price" : "Median Price"
            }
            wrapperStyle={{ fontSize: 12 }}
          />
          <Line
            type="monotone"
            dataKey="avg_price"
            stroke="#2563eb"
            strokeWidth={2}
            dot={false}
            activeDot={{ r: 4 }}
          />
          <Line
            type="monotone"
            dataKey="median_price"
            stroke="#8b5cf6"
            strokeWidth={2}
            dot={false}
            strokeDasharray="5 5"
            activeDot={{ r: 4 }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
