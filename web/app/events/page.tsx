"use client";

import { useState } from "react";

import { AppShell } from "@/components/app/app-shell";
import { ErrorState } from "@/components/app/error-state";
import { FilterPanel } from "@/components/app/filter-panel";
import { LoadingSkeleton } from "@/components/app/loading-skeleton";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { CityEvent, Paginated } from "@/lib/types";
import { formatDateTime } from "@/lib/utils";
import { useApi } from "@/lib/use-api";

export default function EventsPage() {
  const [category, setCategory] = useState("");
  const events = useApi<Paginated<CityEvent>>(`/events/?page_size=100${category ? `&category=${category}` : ""}`);

  return (
    <AppShell>
      <h1 className="text-2xl font-bold">City events</h1>
      <p className="mb-4 text-sm text-muted-foreground">Events published by city administrators. Dates and locations come from the event record.</p>
      <div className="mb-4"><FilterPanel label="Category" value={category} onChange={setCategory} options={[{ value: "community", label: "Community" }, { value: "culture", label: "Culture" }, { value: "civic", label: "Civic" }, { value: "health", label: "Health" }]} /></div>
      {events.loading ? <LoadingSkeleton rows={3} /> : null}
      {events.error ? <ErrorState message={events.error} retry={events.reload} /> : null}
      <div className="grid gap-3 md:grid-cols-2">
        {events.data?.results.map((event) => (
          <Card key={event.id}>
            <CardHeader><CardTitle className="text-base">{event.title}</CardTitle></CardHeader>
            <CardContent className="space-y-1 text-sm">
              <p className="text-muted-foreground">{formatDateTime(event.start_at)}{event.end_at ? ` → ${formatDateTime(event.end_at)}` : ""}</p>
              <p className="capitalize">{event.category}</p>
              {event.description ? <p>{event.description}</p> : null}
              {event.address ? <p>{event.address}</p> : null}
              {event.organizer ? <p className="text-xs text-muted-foreground">Organizer: {event.organizer}</p> : null}
            </CardContent>
          </Card>
        ))}
      </div>
      {events.data && events.data.results.length === 0 ? <p className="text-sm text-muted-foreground">No events published.</p> : null}
    </AppShell>
  );
}
