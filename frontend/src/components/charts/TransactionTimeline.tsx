"use client";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
  Cell,
} from "recharts";
import { TransactionResponse } from "@/lib/types";
import { formatPrice, formatDate } from "@/lib/formatters";

interface TransactionTimelineProps {
  transactions: TransactionResponse[];
}

export function TransactionTimeline({
  transactions,
}: TransactionTimelineProps) {
  if (transactions.length === 0) return null;

  const data = [...transactions]
    .sort(
      (a, b) =>
        new Date(a.date_of_transfer).getTime() -
        new Date(b.date_of_transfer).getTime(),
    )
    .map((tx) => ({
      date: formatDate(tx.date_of_transfer),
      price: tx.price,
      year: new Date(tx.date_of_transfer).getFullYear(),
    }));

  const maxPrice = Math.max(...data.map((d) => d.price));
  const minPrice = Math.min(...data.map((d) => d.price));

  return (
    <div className="w-full h-[200px]">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} margin={{ top: 5, right: 5, bottom: 5, left: 5 }}>
          <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f0f0f0" />
          <XAxis
            dataKey="date"
            tick={{ fontSize: 11, fill: "#9ca3af" }}
            tickLine={false}
            axisLine={false}
          />
          <YAxis
            tickFormatter={(v) => `${(v / 1000).toFixed(0)}k`}
            tick={{ fontSize: 11, fill: "#9ca3af" }}
            tickLine={false}
            axisLine={false}
            width={50}
          />
          <Tooltip
            formatter={(value) => [formatPrice(Number(value)), "Price"]}
            labelStyle={{ color: "#374151", fontWeight: 600 }}
            contentStyle={{
              borderRadius: "8px",
              border: "1px solid #e5e7eb",
              boxShadow: "0 2px 4px rgba(0,0,0,0.05)",
            }}
          />
          <Bar dataKey="price" radius={[4, 4, 0, 0]} maxBarSize={40}>
            {data.map((entry, index) => (
              <Cell
                key={index}
                fill={
                  entry.price === maxPrice
                    ? "#2563eb"
                    : entry.price === minPrice
                      ? "#f59e0b"
                      : "#93c5fd"
                }
              />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
