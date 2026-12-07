import { Badge } from "@/components/ui/badge";
import { STATUS_STYLES } from "@/lib/freshness";

export function StatusBadge({ status }: { status: string }) {
  return <Badge className={STATUS_STYLES[status] ?? "bg-muted text-muted-foreground"}>{status.replaceAll("_", " ")}</Badge>;
}
