import { cn } from "@/lib/utils";

/**
 * A thin line along a panel edge. One pulse travels per successful data
 * refresh; when the feed is not live the line goes flat and the caption says
 * when the data was last updated.
 */
export function PulseLine({ pulsing, caption, className }: { pulsing: boolean; caption?: string; className?: string }) {
  return (
    <div className={cn("space-y-1", className)}>
      <div className="pulse-line" data-pulsing={pulsing ? "true" : "false"} aria-hidden="true" />
      {caption ? <p className="text-xs text-muted-foreground">{pulsing ? caption : `No live reading · ${caption}`}</p> : null}
    </div>
  );
}
