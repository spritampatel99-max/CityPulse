"use client";

import { AirVent, CalendarDays, MapPin, MessageSquareWarning } from "lucide-react";

import { AirQualityCard } from "@/components/app/air-quality-card";
import { AppShell } from "@/components/app/app-shell";
import { DashboardCard } from "@/components/app/dashboard-card";
import { ErrorState } from "@/components/app/error-state";
import { LoadingSkeleton } from "@/components/app/loading-skeleton";
import { TrafficCard } from "@/components/app/traffic-card";
import { WeatherCard } from "@/components/app/weather-card";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { City, Overview, Paginated } from "@/lib/types";
import { formatDateTime } from "@/lib/utils";
import { useApi } from "@/lib/use-api";

export default function DashboardPage() {
  const cities = useApi<Paginated<City>>("/cities/?is_active=true");
  const city = cities.data?.results[0];
  const overview = useApi<Overview>(city ? `/cities/${city.id}/overview/` : null);

  return (
    <AppShell>
      <div className="mb-6">
        <h1 className="text-2xl font-bold">Citizen dashboard</h1>
        <p className="text-sm text-muted-foreground">Every card shows its source and freshness. Unavailable data is never replaced with fake values.</p>
      </div>
      {cities.loading || overview.loading ? <LoadingSkeleton rows={4} /> : null}
      {cities.error ? <ErrorState title="Cannot load cities" message={cities.error} retry={cities.reload} /> : null}
      {overview.error ? <ErrorState title="Cannot load city overview" message={overview.error} retry={overview.reload} /> : null}
      {overview.data ? (
        <div className="space-y-6">
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <DashboardCard title="City" value={overview.data.city.name} description={`Timezone ${overview.data.city.timezone}`} icon={MapPin} />
            <DashboardCard title="Complaints" value={overview.data.complaints.total} description={`Resolved ${overview.data.complaints.resolved}`} icon={MessageSquareWarning} href="/complaints" />
            <DashboardCard title="Upcoming events" value={overview.data.events.length} description="Next events in this city" icon={CalendarDays} href="/events" />
            <DashboardCard title="AQ stations" value={overview.data.map.air_quality_stations} description="Only stations actually configured" icon={AirVent} href="/air-quality" />
          </div>
          <div className="grid gap-4 lg:grid-cols-2">
            <WeatherCard payload={{ ...overview.data.cards.weather, provider: overview.data.cards.weather.provider ?? "Provider" }} />
            <AirQualityCard items={[]} freshness={overview.data.cards.air_quality.freshness} note={overview.data.cards.air_quality.note} />
            <TrafficCard payload={overview.data.cards.traffic} />
            <Card>
              <CardHeader><CardTitle className="text-base">Announcements</CardTitle></CardHeader>
              <CardContent>
                {overview.data.announcements.length ? (
                  <ul className="space-y-2 text-sm">
                    {overview.data.announcements.map((item) => (
                      <li key={item.id} className="rounded border p-2"><p className="font-medium">{item.title}</p><p className="text-xs text-muted-foreground">{formatDateTime(item.published_at)} · {item.severity}</p></li>
                    ))}
                  </ul>
                ) : <p className="text-sm text-muted-foreground">No announcements published.</p>}
              </CardContent>
            </Card>
          </div>
          <p className="text-xs text-muted-foreground">{overview.data.complaints.note}</p>
        </div>
      ) : null}
    </AppShell>
  );
}
