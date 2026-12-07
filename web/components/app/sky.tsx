import { cn } from "@/lib/utils";

/**
 * The dusk sky field. Purely decorative: it carries no numbers and no data.
 * `mix` (0..1) is the air-quality mood; the caption that explains it is the
 * caller's job, next to the reading it describes.
 */
export function Sky({ mix = 0, className, children }: { mix?: number; className?: string; children?: React.ReactNode }) {
  return (
    <div className={cn("sky", className)} style={{ "--mix": Math.min(1, Math.max(0, mix)) } as React.CSSProperties}>
      {children}
    </div>
  );
}
