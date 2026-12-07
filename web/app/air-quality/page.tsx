"use client";

import { AppShell } from "@/components/app/app-shell";
import { AirQualityCard } from "@/components/app/air-quality-card";
import { ErrorState } from "@/components/app/error-state";
import { LoadingSkeleton } from "@/components/app/loading-skeleton";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { AirQualityItem, AirQualityStation, Freshness, Paginated } from "@/lib/types";
import { formatDateTime } from "@/lib/utils";
import { useApi } from "@/lib/use-api";

interface AQCurrent { freshness: Freshness; data: AirQualityItem[]; note?: string }

export default function AirQualityPage() {
  const current = useApi<AQCurrent>("/air-quality/current/?city=delhi");
  const stations = useApi<Paginated<AirQualityStation>>("/air-quality/stations/?city=delhi");

  return (
    <AppShell>
      <h1 className="text-2xl font-bold">Air quality</h1>
      <p className="mb-6 text-sm text-muted-foreground">Only available pollutants are shown. AQI is displayed only when the source supplies it. Missing is not zero, and not every location has a monitoring station.</p>
      <div className="grid gap-4 lg:grid-cols-2">
        <div>
          {current.loading ? <LoadingSkeleton /> : null}
          {current.error ? <ErrorState message={current.error} retry={current.reload} /> : null}
          {current.data ? <AirQualityCard items={current.data.data ?? []} freshness={current.data.freshness} note={current.data.note} /> : null}
        </div>
        <Card>
          <CardHeader><CardTitle className="text-base">Monitoring stations</CardTitle></CardHeader>
          <CardContent>
            {stations.loading ? <LoadingSkeleton rows={2} /> : null}
            {stations.error ? <ErrorState message={stations.error} retry={stations.reload} /> : null}
            {stations.data?.results.length ? (
              <ul className="divide-y text-sm">
                {stations.data.results.map((station) => (
                  <li key={station.id} className="py-2">
                    <p className="font-medium">{station.name}</p>
                    <p className="text-xs text-muted-foreground">Provider: {station.provider_name} · Source: {station.source || "not stated"} · Verified: {formatDateTime(station.verified_at)}</p>
                  </li>
                ))}
              </ul>
            ) : !stations.loading ? <p className="text-sm text-muted-foreground">No stations configured. CityPulse does not assume a monitor exists at any location.</p> : null}
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
