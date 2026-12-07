"use client";

import { useState } from "react";

import { AppShell } from "@/components/app/app-shell";
import { ErrorState } from "@/components/app/error-state";
import { LoadingSkeleton } from "@/components/app/loading-skeleton";
import { SearchBar } from "@/components/app/search-bar";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import type { Paginated, TransportAlert, TransportRoute, TransportStop } from "@/lib/types";
import { formatDateTime } from "@/lib/utils";
import { useApi } from "@/lib/use-api";

interface ScheduleItem { stop: string; route: string; headsign: string; arrival_time: string; departure_time: string }
interface ScheduleResponse { freshness: string; data: ScheduleItem[]; reason?: string; note?: string }

export default function TransportPage() {
  const [query, setQuery] = useState("");
  const [stopId, setStopId] = useState("");
  const routes = useApi<Paginated<TransportRoute>>(`/transport/routes/?search=${encodeURIComponent(query)}`);
  const stops = useApi<Paginated<TransportStop>>(`/transport/stops/?search=${encodeURIComponent(query)}`);
  const alerts = useApi<Paginated<TransportAlert>>("/transport/alerts/");
  const schedule = useApi<ScheduleResponse>(stopId ? `/transport/schedule/?stop_id=${stopId}` : null);
  const positions = useApi<{ freshness: string; reason?: string }>("/transport/vehicle-positions/");

  return (
    <AppShell>
      <h1 className="text-2xl font-bold">Public transport</h1>
      <p className="mb-4 text-sm text-muted-foreground">Imported verified GTFS schedule data only. CityPulse does not assume any agency provides an open feed, and never claims live vehicle tracking without a verified realtime feed.</p>
      <div className="mb-4 max-w-md"><SearchBar placeholder="Search routes or stops..." value={query} onChange={setQuery} /></div>
      <Tabs defaultValue="routes">
        <TabsList>
          <TabsTrigger value="routes">Routes</TabsTrigger>
          <TabsTrigger value="stops">Stops</TabsTrigger>
          <TabsTrigger value="alerts">Alerts</TabsTrigger>
          <TabsTrigger value="schedule">Schedule</TabsTrigger>
        </TabsList>
        <TabsContent value="routes">
          <Card><CardHeader><CardTitle className="text-base">Routes</CardTitle></CardHeader><CardContent>
            {routes.loading ? <LoadingSkeleton rows={2} /> : null}
            {routes.error ? <ErrorState message={routes.error} retry={routes.reload} /> : null}
            {routes.data?.results.length ? <ul className="divide-y text-sm">{routes.data.results.map((route) => <li key={route.id} className="py-2"><span className="font-medium">{route.short_name || route.long_name}</span><span className="ml-2 text-muted-foreground">{route.long_name} · {route.route_type} · {route.agency_name}</span></li>)}</ul> : !routes.loading ? <p className="text-sm text-muted-foreground">No verified routes imported yet.</p> : null}
          </CardContent></Card>
        </TabsContent>
        <TabsContent value="stops">
          <Card><CardHeader><CardTitle className="text-base">Stops</CardTitle></CardHeader><CardContent>
            {stops.loading ? <LoadingSkeleton rows={2} /> : null}
            {stops.data?.results.length ? <ul className="divide-y text-sm">{stops.data.results.map((stop) => <li key={stop.id} className="flex items-center justify-between py-2"><span>{stop.name} <span className="text-muted-foreground">({stop.stop_type})</span></span><button type="button" className="text-primary underline" onClick={() => setStopId(String(stop.id))}>View schedule</button></li>)}</ul> : !stops.loading ? <p className="text-sm text-muted-foreground">No verified stops imported yet.</p> : null}
          </CardContent></Card>
        </TabsContent>
        <TabsContent value="alerts">
          <Card><CardHeader><CardTitle className="text-base">Service alerts</CardTitle></CardHeader><CardContent>
            {alerts.loading ? <LoadingSkeleton rows={2} /> : null}
            {alerts.error ? <ErrorState message={alerts.error} retry={alerts.reload} /> : null}
            {alerts.data?.results.length ? <ul className="space-y-2 text-sm">{alerts.data.results.map((alert) => <li key={alert.id} className="rounded border p-2"><p className="font-medium">{alert.title}</p><p className="text-muted-foreground">{alert.body}</p><p className="text-xs text-muted-foreground">{alert.severity} · {formatDateTime(alert.effective_from)}</p></li>)}</ul> : !alerts.loading ? <p className="text-sm text-muted-foreground">No service alerts available.</p> : null}
          </CardContent></Card>
        </TabsContent>
        <TabsContent value="schedule">
          <Card><CardHeader><CardTitle className="text-base">Schedule {stopId ? `for stop ${stopId}` : ""}</CardTitle></CardHeader><CardContent>
            {!stopId ? <p className="text-sm text-muted-foreground">Select a stop in the Stops tab to view its schedule.</p> : null}
            {schedule.loading ? <LoadingSkeleton rows={2} /> : null}
            {schedule.error ? <ErrorState message={schedule.error} retry={schedule.reload} /> : null}
            {schedule.data?.reason ? <p className="text-sm text-muted-foreground">{schedule.data.reason}</p> : null}
            {schedule.data?.data.length ? <table className="w-full text-sm"><thead><tr className="text-left text-muted-foreground"><th>Route</th><th>Headsign</th><th>Arrival</th><th>Departure</th></tr></thead><tbody>{schedule.data.data.map((item, index) => <tr key={index} className="border-t"><td>{item.route}</td><td>{item.headsign}</td><td>{item.arrival_time}</td><td>{item.departure_time}</td></tr>)}</tbody></table> : null}
            {schedule.data?.note ? <p className="mt-2 text-xs text-muted-foreground">{schedule.data.note}</p> : null}
            {positions.data?.freshness === "unavailable" ? <p className="mt-3 rounded border border-dashed p-2 text-xs text-muted-foreground">Vehicle positions: {positions.data.reason}</p> : null}
          </CardContent></Card>
        </TabsContent>
      </Tabs>
    </AppShell>
  );
}
