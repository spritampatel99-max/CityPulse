"use client";

import dynamic from "next/dynamic";

import { LoadingSkeleton } from "./loading-skeleton";
import type { MapLocation } from "@/lib/types";

const MapInner = dynamic(() => import("./city-map-inner").then((module) => module.CityMapInner), { ssr: false, loading: () => <LoadingSkeleton rows={2} /> });

export function CityMap({ center, locations, height = 360, layerLabel }: { center: { latitude: number; longitude: number }; locations: MapLocation[]; height?: number; layerLabel?: string }) {
  return <MapInner center={center} locations={locations} height={height} layerLabel={layerLabel} />;
}
