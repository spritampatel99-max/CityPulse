"use client";

import "leaflet/dist/leaflet.css";

import { CircleMarker, MapContainer, Popup, TileLayer } from "react-leaflet";

import type { MapLocation } from "@/lib/types";

const TILE_URL = process.env.NEXT_PUBLIC_MAP_TILE_URL ?? "https://tile.openstreetmap.org/{z}/{x}/{y}.png";
const ATTRIBUTION = process.env.NEXT_PUBLIC_MAP_ATTRIBUTION ?? "&copy; OpenStreetMap contributors";

export function CityMapInner({ center, locations, height = 360, layerLabel }: { center: { latitude: number; longitude: number }; locations: MapLocation[]; height?: number; layerLabel?: string }) {
  return (
    <div style={{ height }} className="overflow-hidden rounded-lg border">
      <MapContainer center={[center.latitude, center.longitude]} zoom={11} scrollWheelZoom={false} style={{ height: "100%", width: "100%" }}>
        <TileLayer url={TILE_URL} attribution={ATTRIBUTION} />
        {locations.filter((item) => item.latitude && item.longitude).map((item) => (
          <CircleMarker key={item.id} center={[Number(item.latitude), Number(item.longitude)]} radius={7} pathOptions={{ color: "#0ea5e9", fillColor: "#0ea5e9", fillOpacity: 0.5 }}>
            <Popup>
              <strong>{item.name || "Unnamed location"}</strong>
              <br />{item.location_type}{layerLabel ? ` · ${layerLabel}` : ""}
              {item.address ? <><br />{item.address}</> : null}
              {item.source ? <><br /><span>Source: {item.source}</span></> : null}
            </Popup>
          </CircleMarker>
        ))}
      </MapContainer>
    </div>
  );
}
