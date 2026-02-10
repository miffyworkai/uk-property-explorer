"use client";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from "recharts";
import { EPC_RATING_COLORS } from "@/lib/constants";

interface EPCDistributionChartProps {
  distribution: Record<string, number>;
  height?: number;
}

const RATING_ORDER = ["A", "B", "C", "D", "E", "F", "G"];

export function EPCDistributionChart({
  distribution,
  height = 200,
}: EPCDistributionChartProps) {
  const data = RATING_ORDER.filter((r) => distribution[r] !== undefined).map(
    (rating) => ({
      rating,
      count: distribution[rating] || 0,
      color: EPC_RATING_COLORS[rating] || "#9ca3af",
    }),
  );

  if (data.length === 0) {
    return (
      <div className="flex items-center justify-center h-[150px] text-gray-400 text-sm">
        No EPC data available
      </div>
    );
  }

  const total = data.reduce((sum, d) => sum + d.count, 0);

  return (
    <div style={{ width: "100%", height }}>
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} margin={{ top: 5, right: 5, bottom: 5, left: 5 }}>
          <XAxis
            dataKey="rating"
            tick={{ fontSize: 13, fontWeight: 600 }}
            tickLine={false}
            axisLine={false}
          />
          <YAxis
            tick={{ fontSize: 11, fill: "#9ca3af" }}
            tickLine={false}
            axisLine={false}
            width={45}
          />
          <Tooltip
            formatter={(value) => [
              `${Number(value).toLocaleString()} (${((Number(value) / total) * 100).toFixed(1)}%)`,
              "Certificates",
            ]}
            contentStyle={{
              borderRadius: "8px",
              border: "1px solid #e5e7eb",
              boxShadow: "0 2px 4px rgba(0,0,0,0.05)",
            }}
          />
          <Bar dataKey="count" radius={[4, 4, 0, 0]} maxBarSize={50}>
            {data.map((entry, index) => (
              <Cell key={index} fill={entry.color} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
