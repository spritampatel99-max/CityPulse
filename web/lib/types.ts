export type Freshness = "live" | "recent" | "historical" | "simulated" | "unavailable";

export interface Paginated<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface City {
  id: number;
  uuid: string;
  name: string;
  slug: string;
  timezone: string;
  latitude: string | null;
  longitude: string | null;
  is_active: boolean;
}

export interface ProviderMeta {
  name?: string;
  slug?: string;
  attribution?: string;
  license?: string;
}

export interface FreshPayload<T> {
  freshness: Freshness;
  stale?: boolean;
  kind?: string;
  data: T | null;
  reason?: string;
  provider?: ProviderMeta | string;
  measured_at?: string | null;
  retrieved_at?: string | null;
  attribution?: string;
}

export interface WeatherData {
  temperature_c: string | null;
  humidity_percent: string | null;
  wind_speed_kmh: string | null;
  weather_code?: string;
  units?: Record<string, string>;
}

export interface WeatherHistoryItem {
  id: number;
  temperature_c: string | null;
  humidity_percent: string | null;
  wind_speed_kmh: string | null;
  retrieved_at: string;
  provider_name: string;
}

export interface AirQualityItem {
  freshness: Freshness;
  station: string;
  parameter: string;
  value: string | null;
  unit: string;
  measured_at: string;
  provider: string;
  attribution?: string;
}

export interface AirQualityStation {
  id: number;
  name: string;
  external_id: string;
  station_type: string;
  source: string;
  verified_at: string | null;
  provider_name: string;
  latitude: string | null;
  longitude: string | null;
}

export interface MapLocation {
  id: number;
  uuid: string;
  name: string;
  address: string;
  latitude: string | null;
  longitude: string | null;
  location_type: string;
  source: string;
  verified_at: string | null;
}

export interface Complaint {
  id: number;
  uuid: string;
  tracking_number: string;
  city: number;
  category_name: string;
  title: string;
  status: string;
  priority: string;
  department_name: string | null;
  latitude: string | null;
  longitude: string | null;
  created_at: string;
  updated_at: string;
  description?: string;
  address?: string;
  citizen_name?: string;
  assigned_staff_name?: string | null;
  duplicate_of?: number | null;
  resolved_at?: string | null;
}

export interface ComplaintComment {
  id: number;
  author_name: string;
  body: string;
  is_internal: boolean;
  created_at: string;
}

export interface HistoryItem {
  id: number;
  from_status: string;
  to_status: string;
  changed_by_name?: string;
  note: string;
  created_at: string;
}

export interface CityEvent {
  id: number;
  uuid: string;
  city: number;
  title: string;
  description: string;
  category: string;
  start_at: string;
  end_at: string | null;
  address: string;
  organizer: string;
}

export interface EmergencyService {
  id: number;
  name: string;
  service_type: string;
  phone: string;
  phone_verified: boolean;
  hours: string;
  address: string;
  latitude: string | null;
  longitude: string | null;
  source: string;
  verified_at: string | null;
}

export interface NotificationItem {
  id: number;
  type: string;
  title: string;
  body: string;
  read_at: string | null;
  created_at: string;
}

export interface TransportRoute {
  id: number;
  agency_name: string;
  short_name: string;
  long_name: string;
  route_type: string;
}

export interface TransportStop {
  id: number;
  name: string;
  latitude: string | null;
  longitude: string | null;
  stop_type: string;
}

export interface TransportAlert {
  id: number;
  title: string;
  body: string;
  severity: string;
  effective_from: string | null;
}

export interface User {
  id: number;
  username: string;
  email: string;
  role: string;
  city: number | null;
  department: number | null;
  is_active?: boolean;
  profile?: { display_name: string; timezone: string; preferred_language: string };
}

export interface Overview {
  city: City;
  center: { latitude: string | null; longitude: string | null };
  cards: {
    weather: FreshPayload<{ temperature_c: string | null; humidity_percent: string | null; wind_speed_kmh: string | null }> & { provider?: string; attribution?: string };
    air_quality: { freshness: Freshness; stations: number; note: string };
    traffic: FreshPayload<{ congestion_level: string | null; speed_kmh: string | null }> & { provider?: string };
  };
  announcements: Array<{ id: number; title: string; severity: string; published_at: string }>;
  events: Array<{ id: number; title: string; start_at: string; category: string }>;
  complaints: { total: number; resolved: number; resolution_rate: number | null; note: string };
  map: { air_quality_stations: number; transport_stops: number };
}
