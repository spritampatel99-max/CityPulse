import { Wind } from "lucide-react";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { AirQualityItem, Freshness } from "@/lib/types";
import { formatDateTime, formatNumber } from "@/lib/utils";

import { DataFreshnessIndicator } from "./data-freshness-indicator";
import { ErrorState } from "./error-state";

export function AirQualityCard({ items, freshness, note }: { items: AirQualityItem[]; freshness: Freshness; note?: string }) {
  const aqi = items.find((item) => item.parameter.toLowerCase() === "aqi");
  return (
    <Card>
      <CardHeader className="flex-row items-center justify-between space-y-0">
        <CardTitle className="flex items-center gap-2 text-base"><Wind className="h-4 w-4" aria-hidden="true" />Air quality</CardTitle>
      </CardHeader>
      <CardContent className="space-y-3">
        <DataFreshnessIndicator freshness={freshness} provider={items[0]?.provider} measuredAt={items[0]?.measured_at} />
        {items.length ? (
          <>
            {aqi ? <p className="text-2xl font-semibold">AQI {formatNumber(aqi.value)} <span className="text-sm font-normal text-muted-foreground">(supplied by source)</span></p> : <p className="text-sm text-muted-foreground">AQI not supplied by the source. It is never calculated or invented by CityPulse.</p>}
            <ul className="divide-y text-sm">
              {items.map((item) => (
                <li key={`${item.station}-${item.parameter}`} className="flex items-center justify-between gap-3 py-2">
                  <span><span className="font-medium uppercase">{item.parameter}</span><span className="block text-xs text-muted-foreground">{item.station} · {formatDateTime(item.measured_at)}</span></span>
                  <span className="font-semibold">{item.value === null ? <span className="text-muted-foreground">Missing</span> : formatNumber(item.value, item.unit)}</span>
                </li>
              ))}
            </ul>
          </>
        ) : (
          <ErrorState title="Air quality unavailable" message="No measurements stored. Missing is not zero, and not every location has a monitoring station." />
        )}
        {note ? <p className="text-xs text-muted-foreground">{note}</p> : null}
      </CardContent>
    </Card>
  );
}
