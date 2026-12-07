"use client";

import { useState } from "react";

import { AppShell } from "@/components/app/app-shell";
import { CityMap } from "@/components/app/city-map";
import { ErrorState } from "@/components/app/error-state";
import { FilterPanel } from "@/components/app/filter-panel";
import { LoadingSkeleton } from "@/components/app/loading-skeleton";
import { SearchBar } from "@/components/app/search-bar";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { City, MapLocation, Paginated } from "@/lib/types";
import { useApi } from "@/lib/use-api";

export default function MapPage() {
  const cities = useApi<Paginated<City>>("/cities/?is_active=true");
  const city = cities.data?.results[0];
  const [layer, setLayer] = useState("");
  const [query, setQuery] = useState("");
  const locations = useApi<Paginated<MapLocation>>(city ? `/locations/?city=${city.id}&page_size=100${layer ? `&location_type=${layer}` : ""}${query ? `&search=${encodeURIComponent(query)}` : ""}` : null);
  const center = city?.latitude && city?.longitude ? { latitude: Number(city.latitude), longitude: Number(city.longitude) } : null;

  return (
    <AppShell>
      <h1 className="text-2xl font-bold">City map</h1>
      <p className="mb-6 text-sm text-muted-foreground">Map tiles from a configurable OpenStreetMap-compatible provider with attribution. No bulk tile downloading.</p>
      <div className="mb-4 grid gap-3 md:grid-cols-2">
        <SearchBar placeholder="Search locations..." value={query} onChange={setQuery} />
        <FilterPanel label="Layer" value={layer} onChange={setLayer} options={[{ value: "general", label: "General" }, { value: "hospital", label: "Hospital" }, { value: "school", label: "School" }, { value: "police", label: "Police" }, { value: "fire", label: "Fire" }, { value: "transport", label: "Transport" }]} />
      </div>
      <Card>
        <CardHeader><CardTitle className="text-base">Locations</CardTitle></CardHeader>
        <CardContent>
          {cities.error || locations.error ? <ErrorState message={cities.error ?? locations.error ?? ""} retry={locations.reload} /> : null}
          {locations.loading ? <LoadingSkeleton rows={2} /> : null}
          {center && locations.data ? <CityMap center={center} locations={locations.data.results} height={520} layerLabel={layer || undefined} /> : null}
          {!center && !cities.loading ? <p className="text-sm text-muted-foreground">The city has no coordinates configured, so the map cannot be centered.</p> : null}
        </CardContent>
      </Card>
    </AppShell>
  );
}
