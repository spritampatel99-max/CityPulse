import { CloudSun } from "lucide-react";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { FreshPayload, WeatherData } from "@/lib/types";
import { formatNumber } from "@/lib/utils";

import { DataFreshnessIndicator } from "./data-freshness-indicator";
import { ErrorState } from "./error-state";

export function WeatherCard({ payload }: { payload: FreshPayload<WeatherData> & { provider?: string | { name?: string } } }) {
  const provider = typeof payload.provider === "string" ? payload.provider : payload.provider?.name;
  return (
    <Card>
      <CardHeader className="flex-row items-center justify-between space-y-0">
        <CardTitle className="flex items-center gap-2 text-base"><CloudSun className="h-4 w-4" aria-hidden="true" />Weather</CardTitle>
      </CardHeader>
      <CardContent className="space-y-3">
        <DataFreshnessIndicator freshness={payload.freshness} retrievedAt={payload.retrieved_at} measuredAt={payload.measured_at} provider={provider} />
        {payload.data ? (
          <dl className="grid grid-cols-3 gap-3 text-sm">
            <div><dt className="text-muted-foreground">Temperature</dt><dd className="text-xl font-semibold">{formatNumber(payload.data.temperature_c, "°C")}</dd></div>
            <div><dt className="text-muted-foreground">Humidity</dt><dd className="text-xl font-semibold">{formatNumber(payload.data.humidity_percent, "%")}</dd></div>
            <div><dt className="text-muted-foreground">Wind</dt><dd className="text-xl font-semibold">{formatNumber(payload.data.wind_speed_kmh, "km/h")}</dd></div>
          </dl>
        ) : (
          <ErrorState title="Weather unavailable" message={payload.reason ?? "No weather data has been collected."} />
        )}
      </CardContent>
    </Card>
  );
}
