"use client";

import { useParams } from "next/navigation";

import { AirQualityCard } from "@/components/app/air-quality-card";
import { AppShell } from "@/components/app/app-shell";
import { CityMap } from "@/components/app/city-map";
import { DashboardCard } from "@/components/app/dashboard-card";
import { ErrorState } from "@/components/app/error-state";
import { LoadingSkeleton } from "@/components/app/loading-skeleton";
import { TrafficCard } from "@/components/app/traffic-card";
import { WeatherCard } from "@/components/app/weather-card";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { City, MapLocation, Overview, Paginated } from "@/lib/types";
import { formatDateTime } from "@/lib/utils";
import { useApi } from "@/lib/use-api";

export default function CityOverviewPage() {
  const params = useParams<{ slug: string }>();
  const cities = useApi<Paginated<City>>(`/cities/?slug=${encodeURIComponent(params.slug)}`);
  const city = cities.data?.results[0];
  const overview = useApi<Overview>(city ? `/cities/${city.id}/overview/` : null);
  const locations = useApi<Paginated<MapLocation>>(city ? `/locations/?city=${city.id}&page_size=100` : null);

  return (
    <AppShell>
      <h1 className="text-2xl font-bold">City overview</h1>
      <p className="mb-6 text-sm text-muted-foreground">Configured city: {city?.name ?? "loading"}. Additional cities are added by administrators without redesigning the platform.</p>
      {cities.error ? <ErrorState message={cities.error} retry={cities.reload} /> : null}
      {overview.loading ? <LoadingSkeleton rows={4} /> : null}
      {overview.data ? (
        <div className="space-y-4">
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <DashboardCard title="City" value={overview.data.city.name} description={overview.data.city.timezone} />
            <DashboardCard title="Complaints" value={overview.data.complaints.total} description={`Resolution rate ${overview.data.complaints.resolution_rate ?? "not available"}`} href="/complaints" />
            <DashboardCard title="Transport stops" value={overview.data.map.transport_stops} description="Imported verified stops" href="/transport" />
            <DashboardCard title="AQ stations" value={overview.data.map.air_quality_stations} description="Configured monitoring stations" href="/air-quality" />
          </div>
          <div className="grid gap-4 lg:grid-cols-2">
            <WeatherCard payload={{ ...overview.data.cards.weather, provider: overview.data.cards.weather.provider ?? "Provider" }} />
            <AirQualityCard items={[]} freshness={overview.data.cards.air_quality.freshness} note={overview.data.cards.air_quality.note} />
            <TrafficCard payload={overview.data.cards.traffic} />
            <Card>
              <CardHeader><CardTitle className="text-base">Upcoming events</CardTitle></CardHeader>
              <CardContent>
                {overview.data.events.length ? <ul className="space-y-2 text-sm">{overview.data.events.map((event) => <li key={event.id} className="rounded border p-2"><p className="font-medium">{event.title}</p><p className="text-xs text-muted-foreground">{formatDateTime(event.start_at)} · {event.category}</p></li>)}</ul> : <p className="text-sm text-muted-foreground">No upcoming events.</p>}
              </CardContent>
            </Card>
          </div>
          {locations.data && overview.data.center.latitude && overview.data.center.longitude ? (
            <Card>
              <CardHeader><CardTitle className="text-base">Map overview</CardTitle></CardHeader>
              <CardContent>
                <CityMap center={{ latitude: Number(overview.data.center.latitude), longitude: Number(overview.data.center.longitude) }} locations={locations.data.results} />
              </CardContent>
            </Card>
          ) : null}
        </div>
      ) : null}
    </AppShell>
  );
}
