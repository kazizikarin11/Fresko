# International Weather APIs and NWP Model Data Sources

Research file for SIH26068 "WeatherGPT". This document covers international weather APIs, Numerical Weather Prediction (NWP) model data, climate reanalysis, and the WMO WIS2.0 real-time data-transport standard named in the problem statement's tech stack. Every source below was probed with a live `curl` request or `web_fetch` on the research date; the observed HTTP status and a response sample are recorded per source.

> Companion files: [research_overview.md](./research_overview.md) (master scaffold), [indian_data_sources.md](./indian_data_sources.md) (IMD, MOSDAC, INCOIS, CWC, data.gov.in).

> Context note: Indian government sources documented in `indian_data_sources.md` were repeatedly gated by access controls (HTTP 401/403). The international sources below are the open, reliable fallbacks and complements. The single most strategically important finding in this file is that IMD already publishes real-time data (including CAP alerts) onto the WMO WIS2.0 network, reachable through public MQTT brokers with anonymous credentials. See the WIS2.0 section.

---

## Quick Comparison Table: API Providers

| Provider | Free tier | API key required | Historical / climate support | India coverage | Formats | Observed probe |
|----------|-----------|------------------|-------------------------------|----------------|---------|----------------|
| **Open-Meteo** | Yes, generous (non-commercial, no key) | No | Yes (ERA5 archive from 1940) | Full global grid incl. India | JSON (FlatBuffers option) | HTTP 200 on forecast, archive, air-quality, marine, flood, ensemble |
| **OpenWeatherMap** | Yes, limited (1,000 calls/day on free key) | Yes (appid) | Yes (History API / One Call time-machine, paid) | Global incl. India | JSON, XML | HTTP 401 without key (auth confirmed) |
| **WeatherAPI.com** | Yes (1M calls/month free) | Yes (key param) | Yes (history + future + marine) | Global incl. India | JSON, XML | HTTP 401 without key |
| **Tomorrow.io** | Yes (limited daily/hourly quota) | Yes (apikey) | Yes (historical + climate, higher tiers) | Global incl. India | JSON | HTTP 401 without key |
| **Visual Crossing** | Yes (1,000 records/day free) | Yes (key) | Yes (deep historical back to 1970s) | Global incl. India | JSON, CSV | HTTP 401 without key |
| **NOAA / NWS (api.weather.gov)** | Yes, fully open | No (User-Agent required) | Limited (obs history), US-only forecasts | US only (not India) | GeoJSON, JSON-LD, CAP XML | HTTP 200 |
| **NASA POWER** | Yes, fully open | No | Yes (decades of daily/hourly) | Full global incl. India | JSON, CSV, NetCDF | HTTP 200 |

NWP model / bulk data sources (GFS, ECMWF open data, Copernicus CDS/ERA5, WIS2.0) are documented in their own sections below since they are bulk GRIB2/NetCDF or messaging feeds rather than point REST APIs.

---

## 1. Open-Meteo

- **URL:** https://open-meteo.com (API host `https://api.open-meteo.com`)
- **What it is / who runs it:** An open-source weather API project that aggregates national weather-service NWP models (GFS, ECMWF IFS, ICON, GEM, MeteoFrance, JMA, and more) into a single free JSON REST API. Non-commercial use requires no API key.
- **Data types available:** Forecast (hourly/daily, up to 16 days), historical reanalysis archive (ERA5 / ERA5-Land, back to 1940), air quality (PM2.5, PM10, ozone, pollen), marine (wave height, period, direction), flood (river discharge via GloFAS), ensemble forecasts, climate projections (CMIP6 downscaled), and dedicated model endpoints (GFS, ECMWF, ICON).
- **Auth / cost / limits:** No key for non-commercial use. Soft fair-use limits (roughly 10,000 calls/day, 5,000/hour, 600/minute). A paid API-key tier removes limits and adds a commercial license and SLA. Fully open-source (source and self-hosting available).
- **Formats:** JSON by default; optional FlatBuffers for compact binary responses. Time zones selectable (e.g. `Asia/Kolkata`).
- **Update cadence:** Follows the source models. GFS/ICON refresh every few hours; forecast API typically updated hourly.
- **India coverage:** Full. The underlying global models cover all of India; probes below used Delhi (28.61, 77.21), Chennai coast, and Patna.

### Observed probe results (all HTTP 200)

Forecast (Delhi):
```
GET https://api.open-meteo.com/v1/forecast?latitude=28.61&longitude=77.21&current=temperature_2m,relative_humidity_2m,precipitation&daily=temperature_2m_max,precipitation_sum&timezone=Asia/Kolkata
-> HTTP 200, 752 bytes
{"latitude":28.576448,"longitude":77.18678,"timezone":"Asia/Kolkata",
 "current":{"time":"...","temperature_2m":30.9,"relative_humidity_2m":69,"precipitation":0.00},
 "daily":{"temperature_2m_max":[34.4,34.1,29.7,...]}}
```

Historical archive (ERA5, Delhi, Jan 2020):
```
GET https://archive-api.open-meteo.com/v1/archive?latitude=28.61&longitude=77.21&start_date=2020-01-01&end_date=2020-01-03&daily=temperature_2m_max&timezone=Asia/Kolkata
-> HTTP 200
{"daily":{"time":["2020-01-01","2020-01-02","2020-01-03"],"temperature_2m_max":[17.7,19.5,19.0]}}
```

Other endpoints (each returned HTTP 200):
- Air quality: `https://air-quality-api.open-meteo.com/v1/air-quality?...&current=pm10,pm2_5` -> 200
- Marine: `https://marine-api.open-meteo.com/v1/marine?latitude=13.0&longitude=80.3&current=wave_height` -> 200
- Flood: `https://flood-api.open-meteo.com/v1/flood?latitude=25.6&longitude=85.1&daily=river_discharge` -> 200
- Ensemble: `https://ensemble-api.open-meteo.com/v1/ensemble?...&models=gfs_seamless&hourly=temperature_2m` -> 200

### WeatherGPT integration note
Open-Meteo is the ideal default/fallback provider for WeatherGPT: no key management, one JSON schema across forecast + history + air quality + marine + flood, native time-zone handling, and full India coverage. It directly satisfies Feature 4 (location-specific forecasts), Feature 6 (historical/climate via the ERA5 archive endpoint), and parts of Feature 8 (agri, via soil moisture / evapotranspiration variables). It also gives a no-cost demo path for a hackathon build where IMD API access is restricted. Use the paid key tier only if the product goes commercial.

---

## 2. OpenWeatherMap (OWM)

- **URL:** https://openweathermap.org (API host `https://api.openweathermap.org`)
- **What it is / who runs it:** A widely used commercial freemium weather API company. Its flagship product is **One Call API 3.0** (current, minute forecast for 1 hour, hourly for 48 hours, daily for 8 days, government weather alerts, and historical "time machine" data).
- **Data types:** Current weather, short/medium forecast, One Call 3.0 bundle, historical (time machine), weather maps/tiles, air pollution, geocoding, and government alert relay.
- **Auth / cost / limits:** Requires an `appid` API key. Free key allows ~1,000 calls/day and 60 calls/minute for the basic current/forecast endpoints. **One Call API 3.0 requires a separate "One Call by Call" subscription** (pay-as-you-go with a free daily allowance of ~1,000 calls, then metered). Historical/statistical and bulk products are on higher paid plans.
- **Formats:** JSON (default), XML, and HTML for some endpoints; PNG map tiles.
- **Update cadence:** Current data updated every ~10 minutes; forecasts refreshed on model cycles.
- **India coverage:** Global, includes India at city and coordinate granularity.

### Observed probe results
```
GET https://api.openweathermap.org/data/2.5/weather?q=Delhi&appid=INVALID
-> HTTP 401  {"cod":401,"message":"Invalid API key. Please see https://openweathermap.org/faq#error401 for more info."}

GET https://api.openweathermap.org/data/3.0/onecall?lat=28.61&lon=77.21&appid=INVALID
-> HTTP 401  {"cod":401,"message":"Please note that using One Call 3.0 requires a separate subscription to the One Call by Call plan..."}
```
The 401 responses confirm the endpoints are live and use an API-key auth model; the One Call message confirms the separate-subscription requirement.

### WeatherGPT integration note
Useful as a secondary source for cross-checking current conditions and for its bundled government-alert field. The per-call metering on One Call 3.0 means WeatherGPT should cache aggressively (Redis) and batch by location. For a cost-sensitive Indian deployment serving millions, OWM is better as a validation/redundancy source than the primary feed.

---

## 3. WeatherAPI.com

- **URL:** https://www.weatherapi.com (API host `https://api.weatherapi.com`)
- **What it is:** A commercial weather API with a notably generous free tier. Endpoints: current, forecast (up to 14 days on paid), history, future, marine, astronomy, air quality, sports, time zone, and IP/geo lookup.
- **Auth / cost / limits:** API key passed as `key=` query parameter. Free tier is large (about 1,000,000 calls/month) but limited to shorter forecast range and ~7-day history; longer history and higher call volumes are paid.
- **Formats:** JSON and XML.
- **India coverage:** Global, resolves Indian cities and coordinates.

### Observed probe result
```
GET https://api.weatherapi.com/v1/current.json?q=Delhi
-> HTTP 401  {"error":{"code":1002,"message":"API key is invalid or not provided."}}
```
Confirms live endpoint with query-parameter key auth.

### WeatherGPT integration note
The large free monthly quota makes WeatherAPI.com attractive for a prototype/MVP and for features that need bundled marine + air quality + astronomy in one call (relevant to fisher advisories and agri use cases). Good candidate for the hackathon demo tier.

---

## 4. Tomorrow.io

- **URL:** https://www.tomorrow.io (API host `https://api.tomorrow.io`)
- **What it is:** A commercial "weather intelligence" platform with its own proprietary models plus public model blending. Strong on hyperlocal nowcasting, minute-level precipitation, and a large catalog of derived data layers ("data fields") including road risk, fire index, and agriculture indices.
- **Auth / cost / limits:** API key via `apikey=` parameter. Free tier has limited daily/hourly quotas (e.g. a few hundred to ~500 calls/day depending on plan) and a subset of fields; historical and climate/normals data plus richer fields are on paid tiers.
- **Formats:** JSON.
- **India coverage:** Global, includes India.

### Observed probe result
```
GET https://api.tomorrow.io/v4/weather/realtime?location=delhi
-> HTTP 401  {"code":401001,"type":"Invalid Auth","message":"The method requires authentication but it was not presented or is invalid."}
```
Confirms live endpoint with key-based auth.

### WeatherGPT integration note
Tomorrow.io's derived indices (fire, road, agriculture) could power WeatherGPT's advisory features (Feature 8 agriculture, and heat/road-safety advisories) without building those models in-house. Cost and quota constraints make it a premium add-on rather than the base feed.

---

## 5. Visual Crossing

- **URL:** https://www.visualcrossing.com (API host `https://weather.visualcrossing.com`)
- **What it is:** A commercial weather-data company especially strong on **deep historical weather** and a unified "Timeline" endpoint that seamlessly blends history, current, and forecast in one request.
- **Auth / cost / limits:** API key via `key=` parameter. Free tier allows ~1,000 records/day. Historical data reaches back several decades (to the 1970s in many locations), which is a differentiator for climate analytics.
- **Formats:** JSON and CSV (CSV is convenient for bulk climate downloads).
- **India coverage:** Global, includes India.

### Observed probe result
```
GET https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/Delhi
-> HTTP 401  "No session or key found."
```
Confirms live endpoint requiring a key.

### WeatherGPT integration note
Best fit for Feature 6 (historical weather + climate analytics): "temperature trend for Chennai over the past 10 years" style queries. The Timeline API's single-call blend of past+present+future simplifies the backend. CSV output eases loading into TimescaleDB for trend computation.

---

## 6. NOAA / NWS API (api.weather.gov)

- **URL:** https://api.weather.gov (docs at https://www.weather.gov/documentation/services-web-api)
- **What it is / who runs it:** The US National Weather Service public API. Fully open, no key. Included here as a **reference open-standard example** (its patterns, GeoJSON output, and CAP alert feed are worth emulating) even though its forecasts cover only the United States.
- **Data types:** Point metadata (`/points/{lat},{lon}`), gridded forecasts (`/gridpoints/{office}/{x},{y}` and `/forecast`), observations from stations, and **active alerts** (`/alerts/active`) delivered as CAP-compatible GeoJSON.
- **Auth / cost / limits:** No key. A descriptive `User-Agent` header is required (they ask for an app name and contact). Reasonable rate limits; caching headers provided.
- **Formats:** GeoJSON and JSON-LD (with a rich `@context` ontology); alerts also available as CAP (Common Alerting Protocol) and ATOM/RSS.
- **India coverage:** None for forecasts (US only). Value is the design pattern and the CAP alert model.

### Observed probe results (HTTP 200)
```
GET https://api.weather.gov/points/38.8894,-77.0352   (User-Agent set)
-> HTTP 200. properties.gridId=LWX gridX=97 gridY=71
   forecast: https://api.weather.gov/gridpoints/LWX/97,71/forecast
   forecastGridData: https://api.weather.gov/gridpoints/LWX/97,71

GET https://api.weather.gov/gridpoints/LWX/97,71/forecast
-> HTTP 200. periods[0]: "Today" temp 91 F "Mostly Sunny then Slight Chance Showers And Thunderstorms"

GET https://api.weather.gov/gridpoints/LWX/97,71
-> HTTP 200 (raw gridded forecast values)

GET https://api.weather.gov/alerts/active?area=FL
-> HTTP 200. GeoJSON FeatureCollection of active alerts (CAP fields)
```
The `/points` -> `/gridpoints` -> `/forecast` chaining pattern (resolve a coordinate to a grid cell, then pull the forecast) is a clean model for WeatherGPT's own geocode-to-forecast pipeline.

### WeatherGPT integration note
Not a data source for India, but the **CAP alert schema and the two-step point-to-grid resolution** are directly reusable design references. WeatherGPT should emit and consume CAP-formatted alerts so it interoperates with IMD's CAP feed (see WIS2.0 section) and India's SACHET/CAP infrastructure (see `disaster_warning_systems.md`).

---

## 7. NWP / GFS Model Data (NOAA NOMADS, AWS and Google Open Data)

The Global Forecast System (GFS) is NOAA's flagship global NWP model. Raw GFS output is the backbone for building custom, downscaled Indian forecasts when a hosted API is not enough.

- **What GFS is:** A global spectral model run 4 times per day (00, 06, 12, 18 UTC cycles) out to 384 hours (16 days). The most-used product is the 0.25-degree (`0p25`) horizontal grid.
- **Formats:** GRIB2 (gridded binary). Each file has a companion `.idx` index that enables byte-range partial downloads of specific variables/levels.

### Access paths and observed probes

**a) NOAA NOMADS GRIB filter server** (subset by variable, level, and geographic box before download):
```
GET https://nomads.ncep.noaa.gov/cgi-bin/filter_gfs_0p25.pl
-> HTTP 200
```
The filter server lets you request only the variables and a lat/lon bounding box (e.g. an India window), which massively reduces download size versus full global files.

**b) AWS Open Data GFS bucket** (`noaa-gfs-bdp-pds`, no credentials, S3 REST):
```
GET https://noaa-gfs-bdp-pds.s3.amazonaws.com/?list-type=2&delimiter=/&prefix=gfs.20240101/
-> HTTP 200. CommonPrefixes: gfs.20240101/00/ 06/ 12/ 18/

GET .../?prefix=gfs.20240101/00/atmos/
-> objects like:
   gfs.20240101/00/atmos/gfs.t00z.pgrb2.0p25.f000    (analysis)
   gfs.t00z.pgrb2.0p25.f003, ...f006 ...              (3-hourly forecast steps)
   plus matching .idx index files
```
Path convention: `gfs.<YYYYMMDD>/<CC>/atmos/gfs.t<CC>z.pgrb2.0p25.f<FFF>` where CC is the cycle and FFF the forecast hour.

**c) Google Cloud public GFS bucket** (mirror):
```
GET https://storage.googleapis.com/global-forecast-system/
-> HTTP 200
```

### WRF (local downscaling)
The Weather Research and Forecasting (WRF) model is an open-source limited-area model. Workflow: take GFS (or ECMWF) output as initial + boundary conditions, then run WRF at high resolution (e.g. 3 to 9 km) over an Indian domain to produce hyperlocal forecasts (Feature 4). This is compute-heavy and typically a batch/offline pipeline, not a live API. IMD/NCMRWF run operational WRF and other models domestically (see `indian_data_sources.md`).

### Tooling for GRIB2/NetCDF
- **xarray** + **cfgrib** engine: open GRIB2 as labeled N-dimensional arrays.
- **pygrib**: lower-level GRIB message access.
- **Herbie** (Python): purpose-built downloader for GFS/HRRR/etc. from AWS/NOMADS/Google, including `.idx` byte-range subsetting.
- **wgrib2**, **eccodes**: command-line GRIB inspection/decoding (eccodes is the ECMWF library also used by WIS2box).

### WeatherGPT integration note
GFS is the free raw-model foundation for a custom forecast microservice. Recommended pattern: a scheduled ingestion job pulls only the needed variables over an India bounding box from the AWS bucket via the `.idx` byte-range trick (or the NOMADS filter server), decodes with cfgrib/xarray, and stores derived point/grid values in TimescaleDB for the query engine. WRF can be layered on later for hyperlocal downscaling. This satisfies the problem statement's "integrate international NWP model outputs (GFS, ECMWF)" and "GRIB/NetCDF processing" requirements.

---

## 8. ECMWF Open Data and Copernicus CDS (ERA5)

### 8a. ECMWF Open Data (real-time IFS forecasts)
- **URL:** https://data.ecmwf.int/forecasts (docs https://www.ecmwf.int/en/forecasts/datasets/open-data)
- **What it is:** A free, no-key subset of ECMWF's high-skill IFS forecasts (and AIFS AI model) released under an open license, at 0.25-degree resolution.
- **Auth / cost / limits:** None (open license). Data retained for only a few recent days on the open endpoint (rolling archive). The `ecmwf-opendata` Python client simplifies retrieval.
- **Formats:** GRIB2 (with `.index` files).
- **India coverage:** Global grid, includes India.

Observed probe:
```
GET https://data.ecmwf.int/forecasts/           -> HTTP 200
GET https://data.ecmwf.int/forecasts/20260830/00z/ifs/0p25/oper/  -> HTTP 200
GET https://data.ecmwf.int/forecasts/20260829/00z/ifs/0p25/oper/  -> HTTP 200
(older dates, e.g. 20250601, return HTTP 404 -> confirms short rolling retention window)
```
Path convention: `/forecasts/<YYYYMMDD>/<CC>z/ifs/0p25/oper/`.

### 8b. Copernicus Climate Data Store (CDS) and ERA5 reanalysis
- **URL:** https://cds.climate.copernicus.eu (API base `https://cds.climate.copernicus.eu/api`)
- **What it is:** The EU Copernicus Climate Data Store, home of **ERA5** (hourly global reanalysis from 1940 to near-present, ~31 km grid) and ERA5-Land (~9 km), plus seasonal forecasts and climate projections. The gold standard for climate-trend analysis.
- **Auth / cost / limits:** Free but requires **registration and a CDS API key** (`.cdsapirc` credentials) plus acceptance of dataset licenses. Requests are queued (asynchronous job model). No monetary cost.
- **Formats:** NetCDF and GRIB.
- **India coverage:** Global, includes India.

Observed probe:
```
GET https://cds.climate.copernicus.eu/api
-> HTTP 202  (Accepted - the API is live and responds; full data requests require an authenticated cdsapi client and are processed asynchronously as queued jobs)
```

### WeatherGPT integration note
ECMWF Open Data gives a free, high-quality alternative/complement to GFS for the medium-range forecast microservice (Feature 4). Copernicus/ERA5 is the authoritative backend for Feature 6 (historical + climate analytics): compute rainfall/temperature anomalies and multi-decade trends. Because CDS requests are queued and licensed, WeatherGPT should pre-compute and cache climate normals/anomalies offline rather than call CDS live per user query. Note Open-Meteo's archive API is effectively a hosted, key-free front-end to ERA5 for point queries, so use Open-Meteo for interactive point history and CDS directly only for bulk gridded climate jobs.

---

## 9. WMO WIS2.0 (WMO Information System 2.0) and MQTT Ingestion

This section maps directly to the problem statement's tech-stack item calling for **MQTT / WIS2.0** real-time data transport. It is the highest-value finding in this file.

### What WIS2.0 is
WIS2.0 is the WMO framework for real-time meteorological/hydrological/climate data exchange among all WMO Members. Its technical specifications were approved by INFCOM in October 2022, and it is **gradually replacing the legacy Global Telecommunication System (GTS)**. It is built on open web standards and a publish/subscribe messaging model to lower the barrier so no Member is left behind.

### Architecture (the key pieces)
- **WIS2 Node:** each data-producing centre (a National Meteorological Service like IMD) runs a node that publishes data + metadata.
- **wis2box ("WIS2 in a box"):** the free, open-source (Apache-licensed) reference implementation of a WIS2 Node, shipped as Docker Compose bundles. Its internal stack is itself a useful reference for WeatherGPT:
  - **MQTT broker:** Eclipse **Mosquitto** (the pub/sub backbone)
  - **OGC API:** **pygeoapi** (discover/access data collections)
  - **Object storage:** **MinIO** (S3-compatible) for published data
  - **Search backend:** Elasticsearch; **encoding/decoding:** ecCodes (WMO GRIB/BUFR)
  - **Ops:** nginx proxy, Grafana, Prometheus, Loki
- **Global Broker (GB):** MQTT brokers that aggregate and re-broadcast notification messages from all centres so a subscriber can get worldwide data from one connection. Confirmed live public Global Brokers (port 8883, MQTTS, anonymous `everyone:everyone` credentials):
  - `gb.wis.cma.cn` (China / CMA)
  - `globalbroker.meteo.fr` (France / Meteo-France)
  - `globalbroker.inmet.gov.br` (Brazil / INMET)
  - `wis2globalbroker.nws.noaa.gov` (USA / NOAA-NWS)
- **Global Cache:** caches the actual data objects referenced by notifications.
- **Global Discovery Catalogue (GDC):** searchable catalogue of all datasets. A live GDC instance (Canada/ECCC) was probed at `https://wis2-gdc.weather.gc.ca` (HTTP 200) and used for the findings below.

### Message flow (how a real-time subscriber ingests data)
1. A subscriber opens an MQTT connection to a **Global Broker** and subscribes to a topic (topic hierarchy: `cache/a/wis2/<centre-id>/data/core/<domain>/...`).
2. The broker pushes a small **WIS2 Notification Message** (GeoJSON) whenever new data is published. The message contains metadata plus a **canonical link** (URL) to the actual data object (a BUFR/GRIB/CAP/GeoJSON file).
3. The subscriber downloads the data object from that link (often from a Global Cache or the origin centre).
4. The subscriber decodes it (ecCodes for BUFR/GRIB) and ingests it into its own pipeline.

### India / IMD participation (confirmed live via the GDC probe)
Querying the WIS2 Global Discovery Catalogue for the IMD centre id `in-imd` returned **201 datasets** actively published by India. Probe:
```
GET https://wis2-gdc.weather.gc.ca/collections/wis2-discovery-metadata/items?q=in-imd&limit=100&f=json
-> HTTP 200, numberMatched: 201
```
The IMD CAP-alerts dataset metadata record (`urn:wmo:md:in-imd:cap_alerts`) lists a canonical origin of **`https://wis2box.imd.gov.in/...`** (IMD runs its own wis2box) and these subscribe endpoints:
```
MQTT topic:  cache/a/wis2/in-imd/data/core/weather/advisories-warnings
Brokers:     mqtts://everyone:everyone@gb.wis.cma.cn:8883
             mqtts://everyone:everyone@globalbroker.meteo.fr:8883
             mqtts://everyone:everyone@globalbroker.inmet.gov.br:8883
             mqtts://everyone:everyone@wis2globalbroker.nws.noaa.gov:8883
```
Categories of Indian (`in-imd`) data discovered on WIS2 include:
- `weather/advisories-warnings` -> **CAP alerts** (cyclone, heavy rain, heatwave, etc.)
- `weather/maritime-safety-information/warnings` -> tsunami / marine warnings
- `weather/surface-based-observations/synop`, `.../temp`, `.../ship` -> SYNOP, upper-air (TEMP), ship obs
- `weather/space-based-observations/insat-3dr/imager`, `.../insat-3ds/imager` -> INSAT-3DR / 3DS satellite imagery
- `weather/prediction/forecast/medium-range/deterministic/global`
- `weather/prediction/forecast/nowcasting/deterministic/limited-area` -> nowcasts
- `weather/prediction/forecast/seasonal/probabilistic/global` and `.../hindcast/seasonal/...`
- `weather/experimental/surface-based-observations/rainfall` -> rainfall obs
- `ocean/surface-based-observations/drifting-buoys`, `atmospheric-composition/.../ozone`, `hydrology/experimental`

Note: the IMD origin host `wis2box.imd.gov.in` did not respond to a direct HTTPS probe from this environment (connection failed, HTTP 000). This does not block access, because WIS2 is designed so that notifications and cached data are mirrored through the Global Brokers and Global Cache. This is precisely why WIS2 is more robust than scraping IMD's own web APIs (which, per `indian_data_sources.md`, return 401/403). WeatherGPT can subscribe to a Global Broker and receive IMD data without ever hitting an IMD endpoint directly.

### WeatherGPT integration note (this is the recommended primary real-time path)
WIS2.0 solves the biggest problem uncovered in this research: IMD's own public web APIs are access-restricted, but IMD's authoritative data (including **official CAP alerts**) is openly re-broadcast on WIS2 Global Brokers with anonymous credentials. WeatherGPT should run a persistent **MQTT subscriber microservice** (e.g. `paho-mqtt` in Python, or the `wis2box`/`pywis-pubsub` client) connected to one or more Global Brokers, subscribed to `.../in-imd/data/core/weather/advisories-warnings` (and observation/forecast topics). On each notification it downloads the CAP XML / BUFR / GRIB object, decodes it (ecCodes / a CAP parser), and pushes it into the event-driven alert pipeline (Feature 3) and the RAG data store. This gives WeatherGPT a low-latency, standards-based, officially-sourced feed of Indian warnings and observations, and it maps 1:1 to the problem statement's MQTT/WIS2.0 tech-stack requirement. It also interoperates cleanly with the CAP model referenced in the NOAA/NWS section and India's SACHET CAP system (see `disaster_warning_systems.md`).

---

## 10. NASA POWER (bonus open source for agriculture)

- **URL:** https://power.larc.nasa.gov (API `https://power.larc.nasa.gov/api`)
- **What it is:** NASA's Prediction Of Worldwide Energy Resources: decades of satellite-derived and reanalysis meteorological + solar parameters aimed at agriculture, renewable energy, and building sectors. No key.
- **Formats:** JSON, CSV, NetCDF, ICASA. **India coverage:** global.
- **Observed probe:**
```
GET https://power.larc.nasa.gov/api/temporal/daily/point?parameters=T2M&community=AG&longitude=77.2&latitude=28.6&start=20240101&end=20240103&format=JSON
-> HTTP 200
```
- **WeatherGPT integration note:** Free source of long-run solar radiation, temperature, humidity, and evapotranspiration inputs for the agriculture advisory feature (Feature 8) and for crop-weather analytics, complementing ERA5/Open-Meteo.

---

## 11. Summary and Recommendations for WeatherGPT

1. **Primary real-time Indian feed:** WIS2.0 MQTT subscription to a Global Broker for IMD (`in-imd`) CAP alerts, SYNOP/TEMP observations, INSAT imagery, and nowcasts. Standards-based, officially sourced, and it bypasses the IMD web-API access barrier.
2. **Default point forecast + history API:** Open-Meteo (no key, full India coverage, forecast + ERA5 archive + air quality + marine + flood in one JSON schema). Ideal for the hackathon demo and as production fallback.
3. **Custom NWP microservice:** GFS from the AWS Open Data bucket (byte-range `.idx` subsetting over an India box) and/or ECMWF Open Data, decoded with cfgrib/xarray/Herbie, with optional WRF downscaling for hyperlocal forecasts.
4. **Climate analytics backend:** Copernicus CDS / ERA5 (queued, licensed, cache results offline) for multi-decade trends and anomalies; Open-Meteo archive for interactive point-history queries.
5. **Commercial APIs as redundancy/premium:** WeatherAPI.com (large free quota, good for MVP), OpenWeatherMap (bundled alerts, metered One Call 3.0), Tomorrow.io (derived agri/fire/road indices), Visual Crossing (deep historical + Timeline blend).
6. **Design references:** NOAA/NWS api.weather.gov for the point-to-grid resolution pattern and the CAP alert schema, which aligns WeatherGPT with both WIS2 CAP feeds and India's SACHET.
7. **Agriculture inputs:** NASA POWER for free long-run solar/ET/temperature data.

All endpoints above were probed live: open sources returned HTTP 200 (Open-Meteo family, api.weather.gov, GFS AWS/GCS buckets, ECMWF open data, WIS2 GDC, NASA POWER); commercial APIs returned HTTP 401 without a key, confirming both reachability and their API-key auth model; Copernicus CDS returned HTTP 202 (live, asynchronous). The IMD wis2box origin host was unreachable directly (HTTP 000) but its data is confirmed available through the WIS2 Global Brokers and Discovery Catalogue.
