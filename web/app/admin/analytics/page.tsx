"use client";

import { Download } from "lucide-react";

import { AppShell } from "@/components/app/app-shell";
import { ErrorState } from "@/components/app/error-state";
import { LoadingSkeleton } from "@/components/app/loading-skeleton";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { BASE_URL } from "@/lib/api";
import { useApi } from "@/lib/use-api";

interface CityAnalytics {
  city: string;
  method: string;
  environment: { weather: { count: number; first: string | null; last: string | null }; air_quality: { count: number }; temperature: { mean: number | null; count: number; insufficient: boolean }; pm25: { mean: number | null; count: number } };
  complaints: { total: number; resolved: number; resolution_rate: number | null; by_status: Record<string, number>; note: string };
  transport: { routes: number; stops: number };
  traffic: { count: number };
}

export default function AdminAnalyticsPage() {
  const analytics = useApi<{ cities: CityAnalytics[]; note: string }>("/admin/analytics/");

  return (
    <AppShell>
      <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
        <div><h1 className="text-2xl font-bold">Analytics</h1><p className="text-sm text-muted-foreground">Incomplete data is not complete statistical coverage. Export uses the same filters.</p></div>
        <a href={`${BASE_URL}/admin/analytics/export/`}><Button variant="outline" size="sm"><Download className="h-4 w-4" /> Export CSV</Button></a>
      </div>
      {analytics.loading ? <LoadingSkeleton rows={3} /> : null}
      {analytics.error ? <ErrorState title="Analytics unavailable" message={analytics.error} retry={analytics.reload} /> : null}
      {analytics.data?.cities.map((city) => (
        <Card key={city.city} className="mb-4">
          <CardHeader><CardTitle className="text-base capitalize">{city.city}</CardTitle></CardHeader>
          <CardContent className="grid gap-3 text-sm sm:grid-cols-2 lg:grid-cols-4">
            <div className="rounded border p-3"><p className="text-muted-foreground">Temperature mean</p><p className="text-xl font-semibold">{city.environment.temperature.mean ?? "Insufficient data"}</p><p className="text-xs text-muted-foreground">{city.environment.temperature.count} samples</p></div>
            <div className="rounded border p-3"><p className="text-muted-foreground">PM2.5 mean</p><p className="text-xl font-semibold">{city.environment.pm25.mean ?? "Insufficient data"}</p><p className="text-xs text-muted-foreground">{city.environment.pm25.count} samples</p></div>
            <div className="rounded border p-3"><p className="text-muted-foreground">Complaints</p><p className="text-xl font-semibold">{city.complaints.total}</p><p className="text-xs text-muted-foreground">Resolved {city.complaints.resolved} · rate {city.complaints.resolution_rate ?? "n/a"}</p></div>
            <div className="rounded border p-3"><p className="text-muted-foreground">Transport</p><p className="text-xl font-semibold">{city.transport.routes} routes</p><p className="text-xs text-muted-foreground">{city.transport.stops} stops</p></div>
            <p className="text-xs text-muted-foreground sm:col-span-2 lg:col-span-4">{city.complaints.note} Analytics engine: {city.method}. Weather observations: {city.environment.weather.count}. Traffic observations: {city.traffic.count}.</p>
          </CardContent>
        </Card>
      ))}
      {analytics.data?.note ? <p className="text-xs text-muted-foreground">{analytics.data.note}</p> : null}
    </AppShell>
  );
}
