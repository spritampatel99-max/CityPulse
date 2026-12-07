"use client";

import { AppShell } from "@/components/app/app-shell";
import { DataChart } from "@/components/app/data-chart";
import { ErrorState } from "@/components/app/error-state";
import { LoadingSkeleton } from "@/components/app/loading-skeleton";
import { WeatherCard } from "@/components/app/weather-card";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { FreshPayload, Paginated, WeatherData, WeatherHistoryItem } from "@/lib/types";
import { formatDateTime } from "@/lib/utils";
import { useApi } from "@/lib/use-api";

interface ForecastPayload { data: { hourly?: Record<string, unknown[]>; daily?: Record<string, unknown[]> } | null; freshness: string; provider: string; issued_at: string }

export default function WeatherPage() {
  const current = useApi<FreshPayload<WeatherData> & { provider?: { name?: string } }>("/weather/current/?city=delhi");
  const forecast = useApi<ForecastPayload>("/weather/forecast/?city=delhi");
  const history = useApi<Paginated<WeatherHistoryItem>>("/weather/history/?city=delhi&page_size=50");

  const chartData = (history.data?.results ?? []).slice().reverse().filter((item) => item.temperature_c !== null).map((item) => ({ time: formatDateTime(item.retrieved_at), temperature: Number(item.temperature_c), humidity: item.humidity_percent ? Number(item.humidity_percent) : null }));
  const daily = forecast.data?.data?.daily;

  return (
    <AppShell>
      <h1 className="text-2xl font-bold">Weather</h1>
      <p className="mb-6 text-sm text-muted-foreground">Provider: Open-Meteo when configured. Units and timestamps come from the provider; missing values stay missing.</p>
      <div className="grid gap-4 lg:grid-cols-2">
        <div>
          {current.loading ? <LoadingSkeleton /> : null}
          {current.error ? <ErrorState message={current.error} retry={current.reload} /> : null}
          {current.data ? <WeatherCard payload={{ ...current.data, provider: current.data.provider?.name }} /> : null}
        </div>
        <Card>
          <CardHeader><CardTitle className="text-base">Forecast</CardTitle></CardHeader>
          <CardContent>
            {forecast.error ? <ErrorState message={forecast.error} /> : null}
            {!forecast.data ? <p className="text-sm text-muted-foreground">Loading forecast...</p> : null}
            {forecast.data?.data?.daily && Array.isArray(daily?.time) ? (
              <table className="w-full text-sm">
                <thead><tr className="text-left text-muted-foreground"><th>Date</th><th>Max</th><th>Min</th></tr></thead>
                <tbody>
                  {(daily.time as string[]).slice(0, 7).map((day, index) => (
                    <tr key={day} className="border-t"><td className="py-1">{day}</td><td>{(daily.temperature_2m_max as number[])?.[index] ?? "Missing"} °C</td><td>{(daily.temperature_2m_min as number[])?.[index] ?? "Missing"} °C</td></tr>
                  ))}
                </tbody>
              </table>
            ) : !forecast.error ? <p className="text-sm text-muted-foreground">{forecast.data?.freshness === "unavailable" ? "Forecast unavailable. Configure a provider and run the sync job." : "No forecast data."}</p> : null}
          </CardContent>
        </Card>
      </div>
      <Card className="mt-4">
        <CardHeader><CardTitle className="text-base">Temperature history</CardTitle></CardHeader>
        <CardContent>{history.loading ? <LoadingSkeleton /> : <DataChart data={chartData} xKey="time" series={[{ key: "temperature", label: "Temperature °C" }, { key: "humidity", label: "Humidity %", color: "#22c55e" }]} emptyMessage="No stored weather history yet." />}</CardContent>
      </Card>
    </AppShell>
  );
}
