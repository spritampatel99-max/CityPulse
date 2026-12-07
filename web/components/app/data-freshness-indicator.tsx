import { Badge } from "@/components/ui/badge";
import { FRESHNESS_LABELS, FRESHNESS_STYLES } from "@/lib/freshness";
import type { Freshness } from "@/lib/types";
import { formatDateTime } from "@/lib/utils";

export function DataFreshnessIndicator({ freshness, retrievedAt, measuredAt, provider }: { freshness: Freshness; retrievedAt?: string | null; measuredAt?: string | null; provider?: string }) {
  return (
    <div className="flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
      <Badge className={FRESHNESS_STYLES[freshness]}>{FRESHNESS_LABELS[freshness]}</Badge>
      {provider ? <span>Source: {provider}</span> : null}
      {measuredAt ? <span>Measured: {formatDateTime(measuredAt)}</span> : null}
      {retrievedAt ? <span>Retrieved: {formatDateTime(retrievedAt)}</span> : null}
    </div>
  );
}
