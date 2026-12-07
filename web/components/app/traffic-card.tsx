import { Gauge } from "lucide-react";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { FreshPayload } from "@/lib/types";
import { formatNumber } from "@/lib/utils";

import { DataFreshnessIndicator } from "./data-freshness-indicator";
import { ErrorState } from "./error-state";

export function TrafficCard({ payload }: { payload: FreshPayload<{ congestion_level: string | null; speed_kmh: string | null }> & { provider?: string } }) {
  return (
    <Card>
      <CardHeader><CardTitle className="flex items-center gap-2 text-base"><Gauge className="h-4 w-4" aria-hidden="true" />Traffic</CardTitle></CardHeader>
      <CardContent className="space-y-3">
        <DataFreshnessIndicator freshness={payload.freshness} retrievedAt={payload.retrieved_at} provider={payload.provider} />
        {payload.data ? (
          <dl className="grid grid-cols-2 gap-3 text-sm">
            <div><dt className="text-muted-foreground">Congestion</dt><dd className="text-xl font-semibold capitalize">{payload.data.congestion_level ?? "Unknown"}</dd></div>
            <div><dt className="text-muted-foreground">Speed</dt><dd className="text-xl font-semibold">{formatNumber(payload.data.speed_kmh, "km/h")}</dd></div>
          </dl>
        ) : (
          <ErrorState title="No verified traffic source" message={payload.reason ?? "Live traffic is not claimed without a verified source."} />
        )}
      </CardContent>
    </Card>
  );
}
