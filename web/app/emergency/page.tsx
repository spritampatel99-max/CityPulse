"use client";

import { useState } from "react";

import { AppShell } from "@/components/app/app-shell";
import { ErrorState } from "@/components/app/error-state";
import { FilterPanel } from "@/components/app/filter-panel";
import { LoadingSkeleton } from "@/components/app/loading-skeleton";
import { SearchBar } from "@/components/app/search-bar";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { EmergencyService, Paginated } from "@/lib/types";
import { formatDateTime } from "@/lib/utils";
import { useApi } from "@/lib/use-api";

export default function EmergencyPage() {
  const [type, setType] = useState("");
  const [query, setQuery] = useState("");
  const services = useApi<Paginated<EmergencyService>>(`/emergency-services/?page_size=100${type ? `&service_type=${type}` : ""}${query ? `&search=${encodeURIComponent(query)}` : ""}`);

  return (
    <AppShell>
      <h1 className="text-2xl font-bold">Emergency directory</h1>
      <p className="mb-4 rounded border border-amber-300 bg-amber-50 p-3 text-sm text-amber-900 dark:border-amber-800 dark:bg-amber-950 dark:text-amber-100">This is an informational directory, not an emergency dispatch service. For emergencies, contact official emergency services directly.</p>
      <div className="mb-4 grid gap-3 md:grid-cols-2">
        <SearchBar placeholder="Search hospitals, police, fire..." value={query} onChange={setQuery} />
        <FilterPanel label="Type" value={type} onChange={setType} options={[{ value: "hospital", label: "Hospital" }, { value: "police", label: "Police" }, { value: "fire", label: "Fire" }, { value: "emergency", label: "Emergency" }]} />
      </div>
      {services.loading ? <LoadingSkeleton rows={3} /> : null}
      {services.error ? <ErrorState message={services.error} retry={services.reload} /> : null}
      {services.data?.results.length ? (
        <div className="grid gap-3 md:grid-cols-2">
          {services.data.results.map((service) => (
            <Card key={service.id}>
              <CardHeader><CardTitle className="text-base">{service.name}</CardTitle></CardHeader>
              <CardContent className="space-y-1 text-sm">
                <p className="capitalize text-muted-foreground">{service.service_type} {service.hours ? `· ${service.hours}` : ""}</p>
                {service.address ? <p>{service.address}</p> : null}
                <p>{service.phone ? <>{service.phone} {service.phone_verified ? "" : <span className="text-xs text-amber-600">(not verified)</span>}</> : <span className="text-muted-foreground">Contact not provided</span>}</p>
                <p className="text-xs text-muted-foreground">Source: {service.source || "not stated"} · Verified: {formatDateTime(service.verified_at)}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      ) : !services.loading ? <p className="text-sm text-muted-foreground">No verified emergency directory records imported. CityPulse never fabricates addresses or telephone numbers.</p> : null}
    </AppShell>
  );
}
