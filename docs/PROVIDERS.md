# Data providers

All facts below are a research summary and must be re-verified against current official documentation before production use. CityPulse never asserts a provider response it has not received, and adapters never invent data on failure.

## Open-Meteo (weather)

- Base: `https://api.open-meteo.com/v1/forecast` (historical/archive endpoints also exist).
- Auth: no key for free non-commercial use; commercial use requires a license per their terms.
- Parameters: `latitude`, `longitude` (required), `current`, `hourly`, `daily`, `timezone`, units.
- Response: JSON with `current`, `hourly`, `daily`, unit objects and timezone metadata; missing values are `null`.
- Rate limits: free tier has daily/hourly caps (verify current numbers); HTTP 429 on exceed.
- Licence/attribution: largely CC BY 4.0; display "Weather data by Open-Meteo.com".
- Caching: server-side per provider guidance; cache key includes coordinates, parameters and units.
- Delhi availability: global model covers Delhi; it is not a station observation.
- Open-Meteo Air Quality is a separate **modelled** product; keep it distinct from OpenAQ station observations.

Implementation: `backend/apps/providers/adapters/open_meteo.py`, task `sync_weather`.

## OpenAQ (air quality)

- Base: `https://api.openaq.org/v3` (locations, latest measurements, parameters).
- Auth: API key required, sent in `X-API-Key`; key is read from `OPENAQ_API_KEY` and never logged or sent to the frontend.
- Parameters: coordinates + radius, bbox, parameter ids, limits, date ranges.
- Response: JSON station/sensor metadata and measurements; licenses vary per source and appear in metadata.
- Rate limits: free tier limits apply (verify current values); HTTP 429 possible.
- Availability: **do not assume a monitor exists at every Delhi location.** Coverage depends on third-party sources.
- AQI is only displayed when the source supplies it. Missing pollutants stay missing.

Implementation: `backend/apps/providers/adapters/openaq.py`, task `sync_air_quality`.

## OpenStreetMap / Overpass / Nominatim (maps)

- OSM data is ODbL; attribution "© OpenStreetMap contributors" is required.
- Tile server is configurable; respect the tile usage policy (no bulk downloading, identify clients).
- Overpass API is a shared public resource: cache imports, do not hammer it.
- Nominatim has a strict usage policy; self-host for production geocoding.

## data.gov.in

- Base: `https://api.data.gov.in/resource/{resource-id}` with `api-key`.
- Auth: key required (`DATA_GOV_IN_API_KEY`), not assumed.
- Datasets vary; licences are usually GODL or dataset-specific. Only use Delhi datasets that are appropriate and verified.

## GTFS (public transport)

- GTFS Schedule: zipped CSVs (agency, stops, routes, trips, stop_times, calendar, calendar_dates, shapes).
- GTFS Realtime: protobuf feeds (vehicle positions, trip updates, service alerts).
- No particular Indian agency is assumed to publish an open feed. If a live feed is not verified, the UI reports `unavailable` for vehicle positions and only schedule data is shown.
- Import only verified datasets and record licence/source.

## Cross-cutting rules

- Adapters: timeout, retries with backoff, redacted request logs (`api_request_logs`), cache, provenance.
- Credentials: environment/secret manager only; `ApiProvider.secret_ref` stores a **name**, never a value.
- Failures: `unavailable` with a reason; never a fake fallback.
- Freshness: every payload includes provider, measured/retrieved timestamps, units and attribution.
