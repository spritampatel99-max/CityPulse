import type { LucideIcon } from "lucide-react";
import { ArrowUpRight } from "lucide-react";
import Link from "next/link";

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { cn } from "@/lib/utils";

export function DashboardCard({ title, description, value, icon: Icon, href, tone }: { title: string; description?: string; value: string | number; icon?: LucideIcon; href?: string; tone?: string }) {
  const content = (
    <Card className="h-full transition-colors hover:border-primary/40">
      <CardHeader className="flex-row items-start justify-between space-y-0">
        <div>
          <CardTitle className="text-sm font-medium text-muted-foreground">{title}</CardTitle>
          <p className={cn("mt-2 text-2xl font-semibold", tone)}>{value}</p>
          {description ? <CardDescription className="mt-1">{description}</CardDescription> : null}
        </div>
        <div className="flex items-center gap-2">
          {Icon ? <Icon className="h-5 w-5 text-muted-foreground" aria-hidden="true" /> : null}
          {href ? <ArrowUpRight className="h-4 w-4 text-muted-foreground" aria-hidden="true" /> : null}
        </div>
      </CardHeader>
      <CardContent />
    </Card>
  );
  return href ? <Link href={href} className="block focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary">{content}</Link> : content;
}
