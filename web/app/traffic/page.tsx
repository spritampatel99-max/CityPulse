"use client";

import { AppShell } from "@/components/app/app-shell";
import { DataChart } from "@/components/app/data-chart";
import { ErrorState } from "@/components/app/error-state";
import { LoadingSkeleton } from "@/components/app/loading-skeleton";
import { TrafficCard } from "@/components/app/traffic-card";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { FreshPayload, Paginated } from "@/lib/types";
import { formatDateTime } from "@/lib/utils";
import { useApi } from "@/lib/use-api";

interface TrafficHistory { id: number; road_name: string; congestion_level: string; speed_kmh: string | null; observed_at: string; data_source: string; provider_name: string }

export default function TrafficPage() {
  const current = useApi<FreshPayload<{ congestion_level: string | null; speed_kmh: string | null }> & { provider?: string }>("/traffic/current/?city=delhi");
  const history = useApi<Paginated<TrafficHistory>>("/traffic/history/?city=delhi&page_size=50");
  const chart = (history.data?.results ?? []).slice().reverse().filter((row) => row.speed_kmh !== null).map((row) => ({ time: formatDateTime(row.observed_at), speed: Number(row.speed_kmh) }));

  return (
    <AppShell>
      <h1 className="text-2xl font-bold">Traffic</h1>
      <p className="mb-6 text-sm text-muted-foreground">No live traffic is claimed without a verified official source. Historical or clearly labelled demonstration data is shown instead.</p>
      <div className="grid gap-4 lg:grid-cols-2">
        <div>{current.loading ? <LoadingSkeleton /> : null}{current.error ? <ErrorState message={current.error} retry={current.reload} /> : null}{current.data ? <TrafficCard payload={current.data} /> : null}</div>
        <Card>
          <CardHeader><CardTitle className="text-base">Speed history</CardTitle></CardHeader>
          <CardContent>{history.loading ? <LoadingSkeleton /> : <DataChart data={chart} xKey="time" series={[{ key: "speed", label: "Speed km/h", color: "#f59e0b" }]} emptyMessage="No traffic observations stored." />}</CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
