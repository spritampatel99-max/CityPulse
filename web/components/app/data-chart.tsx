"use client";

import { Bar, BarChart, CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { ErrorState } from "./error-state";

export interface Series { key: string; label: string; color?: string }

export function DataChart({ data, xKey, series, type = "line", emptyMessage = "No data available for this chart." }: { data: Array<Record<string, unknown>>; xKey: string; series: Series[]; type?: "line" | "bar"; emptyMessage?: string }) {
  if (!data.length) return <ErrorState title="No chart data" message={emptyMessage} />;
  const Chart = type === "line" ? LineChart : BarChart;
  return (
    <div className="h-64 w-full" role="img" aria-label={`${type} chart`}>
      <ResponsiveContainer width="100%" height="100%">
        <Chart data={data}>
          <CartesianGrid strokeDasharray="3 3" className="opacity-30" />
          <XAxis dataKey={xKey} tick={{ fontSize: 12 }} />
          <YAxis tick={{ fontSize: 12 }} />
          <Tooltip />
          <Legend />
          {series.map((item) => type === "line" ? <Line key={item.key} type="monotone" dataKey={item.key} name={item.label} stroke={item.color ?? "#0ea5e9"} dot={false} /> : <Bar key={item.key} dataKey={item.key} name={item.label} fill={item.color ?? "#0ea5e9"} />)}
        </Chart>
      </ResponsiveContainer>
    </div>
  );
}
