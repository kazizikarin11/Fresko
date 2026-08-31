# Indian Meteorological and Earth-Science Data Sources

Research for SIH26068 "WeatherGPT". This file documents the Indian (Ministry of Earth Sciences and ISRO ecosystem) data sources that can feed the WeatherGPT platform. Every access status below was captured from an actual probe (curl and/or the headless agent-browser) on the research date. Where a source was unreachable or gated, the barrier is documented explicitly rather than fabricated.

> Probing environment note: the sandbox outbound IP was `98.93.101.10`. Several Indian government API endpoints use IP allow-listing or bot protection, so an access status of 401/403/000 from this sandbox does NOT always mean the endpoint is dead for an allow-listed production server. This distinction is called out per source and matters for the WeatherGPT deployment plan.

Screenshots captured during this research are saved under `/projects/sandbox/.kiro/artifacts/screenshots/`:

- `*-imd-home.png` (IMD Mausam home)
- `*-imd-warnings-gis.png` (IMD district-wise colour-coded warnings map)
- `*-incois-home.png` (INCOIS home)
- `*-incois-highwave.png` (INCOIS High Wave / Swell Surge alerts)
- `*-mosdac-home.png` (MOSDAC home)
- `*-iitm-home.png` (IITM Pune home)
- `*-bhuvan.png` (ISRO Bhuvan geoportal)
- `*-datagovin.png` (data.gov.in, which returned "Access Denied" to the headless browser but is reachable via curl and the API)

---

## Access status summary (observed)

| Source | Endpoint probed | Observed status | Note |
|--------|-----------------|-----------------|------|
| IMD Mausam | `https://mausam.imd.gov.in` | HTTP 200 | Public portal up |
| IMD City | `https://city.imd.gov.in` | HTTP 200 (redirects to `/citywx/responsive/`) | Public portal up |
| IMD current weather API | `https://mausam.imd.gov.in/api/current_wx_api.php` | HTTP 401 | Body: "Your IP/Domain needs to be whitelisted" |
| IMD city weather API | `https://city.imd.gov.in/api/cityweather.php` | HTTP 401 | Body: "IP needs to be whitelisted" |
| IMD district warnings (GIS) | `.../responsive/districtWiseWarningGIS.php` | HTTP 200 | Colour-coded warning map |
| IMD subdivision warnings | `.../imd_latest/contents/subdivisionwise-warning.php` | HTTP 200 | Text/HTML warnings |
| IMD seasonal forecast | `.../responsive/seasonal_forecast.php` | HTTP 200 | Long-range/seasonal |
| IITM Pune | `https://tropmet.res.in` (and `www.`) | HTTP 200 | `iitm.tropmet.res.in` did NOT resolve/connect (HTTP 000); use `tropmet.res.in` |
| IITM ERPAS | `https://www.tropmet.res.in/erpas/` | HTTP 200 | Extended range prediction |
| IITM CCCR climate portal | `https://cccr.tropmet.res.in/climate-data-portal.php` | HTTP 000 | Subdomain not reachable from sandbox |
| IITM Monsoon Mission | `https://monsoon-mission.tropmet.res.in/` | HTTP 000 | Subdomain not reachable from sandbox |
| INCOIS | `https://incois.gov.in/site/index.jsp` | HTTP 200 | Public portal up |
| INCOIS High Wave alerts | `.../site/services/hwa.jsp` | HTTP 200 | Reachable |
| INCOIS forecast | `.../site/forecast.jsp` | HTTP 200 | Reachable |
| INCOIS data holdings | `.../site/dataholdings.jsp` | HTTP 200 | Reachable |
| INCOIS LAS / SARAL / GIS / tsunami subdomains | `las.incois.gov.in`, `saral.incois.gov.in`, `gis.incois.gov.in`, `tsunami.incois.gov.in` | HTTP 000 | Subdomains not reachable from sandbox |
| MOSDAC | `https://www.mosdac.gov.in/` | HTTP 200 | Public portal up |
| MOSDAC data download API manual | `.../downloadapi-manual` | HTTP 200 | Documented Python client + login model |
| MOSDAC RSS | `https://mosdac.gov.in/rss.xml` | HTTP 200 (`application/rss+xml`) | Machine-readable feed |
| ISRO Bhuvan | `https://bhuvan.nrsc.gov.in` | HTTP 302 -> `/ngmaps` (200) | Geoportal up |
| Bhuvan thematic app | `https://bhuvan-app1.nrsc.gov.in/2dresources/thematic/` | HTTP 403 | Directory listing blocked |
| NCMRWF | `https://ncmrwf.gov.in`, `https://www.ncmrwf.gov.in`, `http://14.139.63.147` | HTTP 000 (timeout, 30s+) | DNS resolves to 14.139.63.147 but no HTTP response from sandbox |
| data.gov.in portal | `https://www.data.gov.in/` | HTTP 200 (curl); "Access Denied" to headless browser | Bot protection on browser UA |
| data.gov.in API | `https://api.data.gov.in/resource/<id>?api-key=...` | HTTP 429 with valid sample key; HTTP 400/"Authorization field missing" without key | API is live; key model confirmed |

---

## 1. India Meteorological Department (IMD)

- **URLs:** `https://mausam.imd.gov.in` (main Mausam portal), `https://city.imd.gov.in` (city weather, redirects to `/citywx/responsive/`), `https://nwp.imd.gov.in` (NWP products, HTTP 200), `https://internal.imd.gov.in` (HTTP 200).
- **Operator:** India Meteorological Department, Ministry of Earth Sciences (MoES), Government of India. IMD is the national meteorological authority and the sponsoring organisation for SIH26068.

### Data types available
- **Current weather / observations:** surface station observations (temperature, humidity, wind, rainfall, pressure) via the Automatic Weather Station (AWS) and Automatic Rain Gauge (ARG) network.
- **Forecasts:** nowcast (0-3 hour), city/station forecasts (up to 7 days on `city.imd.gov.in`), district and sub-division forecasts, all-India forecast bulletin, and seasonal / long-range forecasts (`seasonal_forecast.php`).
- **Warnings (colour-coded):** IMD's four-tier impact-based warning system. The district-wise GIS warning page (`districtWiseWarningGIS.php`) returned HTTP 200 and its markup contained the warning colour classes. The four levels are:
  - **Green** = No warning / No action.
  - **Yellow** = Be aware / Be updated.
  - **Orange** = Be prepared.
  - **Red** = Take action.
- **Nowcast / severe weather:** thunderstorm, lightning, heavy rain, heatwave, cold wave, fog nowcasts issued for districts.
- **Radar:** Doppler Weather Radar (DWR) mosaics and station imagery are published on the Mausam portal radar section (individual legacy radar image paths such as `/Radar/caz_ang.gif` returned HTTP 404, so the exact current image path must be discovered from the live radar page; the radar product itself is public on the portal).
- **Satellite:** INSAT-derived cloud imagery mirrored on the portal (primary satellite archive is MOSDAC, see section 4).
- **Agromet:** District Agromet Advisory Service (DAMS / Meghdoot app ecosystem) bi-weekly crop advisories linked to forecasts.

### Access mechanism, auth model, and observed status
- The **public web portals** are open (HTTP 200) and serve HTML/GIS pages that can be scraped or embedded.
- The **JSON API endpoints** `current_wx_api.php` and `cityweather.php` returned **HTTP 401** with an explicit body message: `"Your IP/Domain <ip> needs to be whitelisted"` / `"IP <ip> needs to be whitelisted"`. Adding a `Referer` header and station `id` parameters did NOT change the result. This confirms the barrier is **server-side IP allow-listing**, not a missing referer or parameter. For a production WeatherGPT deployment, IMD would need to allow-list the server's static IP (an institutional / MoU arrangement), after which these endpoints return JSON keyed by station id.
- Station IDs (5-digit WMO-style, for example 42182 for Delhi Safdarjung) are the query key for the city/station endpoints once access is granted.

### Formats
- HTML / GIS pages (portal), JSON (the allow-listed `.php` APIs), images (GIF/PNG for radar and satellite), PDF (bulletins). IMD also issues warnings in CAP (Common Alerting Protocol) XML through the SACHET / CAP feed ecosystem (covered in `disaster_warning_systems.md`).

### Licensing / cost
- Public portal content is free to view. Programmatic API access is free of monetary cost but gated by IP allow-listing and, for bulk/historical data, by IMD's Data Supply Policy (historical station data from the National Data Centre, Pune is a paid/registered service for large volumes).

### WeatherGPT integration
- IMD is the **primary authoritative source** for the platform. Integration path: (1) request IP allow-listing / a data MoU so `current_wx_api.php` and `cityweather.php` return live JSON for RAG grounding; (2) scrape or embed the district-wise colour-coded warning GIS page and drive the proactive alert pipeline off it (map Red/Orange/Yellow/Green to notification severity); (3) mirror radar and satellite imagery for visual answers; (4) surface Agromet advisories for the agriculture feature. Until allow-listing is granted, fall back to public HTML pages plus international NWP (see `international_apis_and_nwp.md`) and clearly label the source.

---

## 2. Indian Institute of Tropical Meteorology (IITM), Pune

- **URLs:** `https://tropmet.res.in` and `https://www.tropmet.res.in` (both HTTP 200). Note: the briefing's `iitm.tropmet.res.in` host did NOT connect from the sandbox (HTTP 000); the working canonical host is `tropmet.res.in`.
  - Extended Range Prediction: `https://www.tropmet.res.in/erpas/` (HTTP 200).
  - Monsoon Mission: `https://monsoon-mission.tropmet.res.in/` (linked from the site; HTTP 000 from sandbox, subdomain not reachable here).
  - Climate data (CCCR): `https://cccr.tropmet.res.in/climate-data-portal.php` (linked; HTTP 000 from sandbox).
  - Seasonal / temperature-and-precipitation prediction system: `http://srf.tropmet.res.in/srf/ts_prediction_system/index.php` (linked).
- **Operator:** Indian Institute of Tropical Meteorology, an autonomous institute under MoES. IITM is India's core climate and monsoon research institute and runs the National Monsoon Mission and the Extended Range Prediction system.

### Data types available (from live link structure)
- **Extended Range Prediction (ERPAS):** week-2 to week-4 probabilistic forecasts of rainfall and temperature, used for the medium-to-extended forecast horizon.
- **Monsoon Mission products:** coupled model seasonal forecasts, monsoon onset/withdrawal, and research model outputs.
- **Climate Change Research (CCCR) data portal:** downscaled CMIP climate projections, IITM-ESM earth system model outputs, and regional climate data for India (climate analytics use case).
- **Data Archival page** (`Data Archival-51-Page`): observational and model archives for research users.

### Access mechanism, auth model, and observed status
- Main site pages are public (HTTP 200). The **specialised sub-portals** (CCCR climate data portal, Monsoon Mission, SRF prediction system) were unreachable from this sandbox (HTTP 000) but are documented public research portals; access typically requires **free registration** for bulk data download. No open REST/JSON API was advertised on the pages inspected.

### Formats
- NetCDF and GRIB for model/climate data (standard for CMIP and NWP outputs), plus PDF/HTML for forecast summaries and images for maps.

### Licensing / cost
- Research/education use is free after registration. Bulk climate projection data (CCCR) is distributed under standard research data-sharing terms.

### WeatherGPT integration
- IITM feeds the **extended-range and seasonal horizon** of WeatherGPT (week-2 to seasonal), complementing IMD's short-range and international NWP. The CCCR climate projections back the **historical / climate-analytics feature** ("how has monsoon rainfall changed over 20 years"). Because there is no live API, integration is a periodic batch download (NetCDF via `xarray`) into the platform's time-series/geo store, refreshed when new ERPAS and seasonal runs publish.

---

## 3. Indian National Centre for Ocean Information Services (INCOIS)

- **URLs:** `https://incois.gov.in` (redirects to `/site/index.jsp`, HTTP 200).
  - High Wave / Swell Surge alerts: `https://incois.gov.in/site/services/hwa.jsp` (HTTP 200).
  - Forecast: `https://incois.gov.in/site/forecast.jsp` (HTTP 200).
  - Data holdings: `https://incois.gov.in/site/dataholdings.jsp` (HTTP 200).
  - Tsunami Early Warning: `https://tsunami.incois.gov.in/TEWS/` (linked; subdomain HTTP 000 from sandbox).
  - Live Access Server / SARAL / GIS: `las.incois.gov.in`, `saral.incois.gov.in`, `gis.incois.gov.in` (all HTTP 000 from sandbox).
- **Operator:** Indian National Centre for Ocean Information Services, an autonomous body under MoES, Hyderabad. National authority for ocean information and the Indian Tsunami Early Warning Centre (ITEWC).

### Data types available
- **Ocean State Forecast (OSF):** wave height, wave direction/period, sea surface currents, sea surface temperature, mixed-layer depth (up to ~5 days).
- **High Wave / Swell Surge Alerts:** coastal warnings (confirmed page live) targeted at fishermen and coastal communities.
- **Tsunami Early Warning (ITEWC):** 24x7 tsunami detection and bulletins for the Indian Ocean rim (INCOIS is a regional tsunami service provider).
- **Storm surge forecasts:** during cyclones, for the east and west coasts.
- **Potential Fishing Zone (PFZ) advisories:** chlorophyll + SST derived fishing-zone guidance for the fisher community.
- **Data holdings:** in-situ buoy (moored buoys, Argo floats), satellite-derived ocean parameters, and model outputs (documented on `dataholdings.jsp`).
- **GIS / Live Access Server:** INCOIS runs an ArcGIS REST services stack (`gis.incois.gov.in/server/rest/services`) and a LAS (`las.incois.gov.in`) for gridded ocean data subsetting.

### Access mechanism, auth model, and observed status
- Main portal and service pages are public (HTTP 200). The **machine-readable services** (ArcGIS REST, LAS, SARAL altimetry, tsunami TEWS) live on subdomains that were **not reachable from this sandbox (HTTP 000)** but are documented, publicly listed services; the ArcGIS REST endpoint typically returns JSON/GeoJSON and supports WMS/WMTS. INCOIS also disseminates PFZ and OSF advisories via SMS, app, and email (registration-based) and offers a mobile app.

### Formats
- NetCDF (gridded ocean model output), JSON/GeoJSON and WMS/WMTS (ArcGIS REST GIS services), text/HTML bulletins, images (maps), and CAP-style alert dissemination for high-wave and tsunami warnings.

### Licensing / cost
- Free public advisories; bulk data via registration under INCOIS data policy. No monetary cost documented.

### WeatherGPT integration
- INCOIS powers the **coastal / marine and fisher-facing features** and part of **Feature 7 (disaster integration)**. Integration path: consume the Ocean State Forecast and High Wave alerts (and, where allow-listed, the ArcGIS REST GIS layers) to answer "is it safe to go to sea today" in coastal languages; relay tsunami and storm-surge bulletins into the proactive alert pipeline; surface PFZ advisories for fishermen. Because key services are on gated subdomains, production access needs INCOIS registration / an institutional agreement.

---

## 4. MOSDAC (ISRO / Space Applications Centre) and ISRO Bhuvan

### 4a. MOSDAC - Meteorological and Oceanographic Satellite Data Archival Centre
- **URL:** `https://www.mosdac.gov.in/` (HTTP 200). Operated by the Space Applications Centre (SAC), ISRO, Ahmedabad. This is the primary Indian satellite meteorology archive.
- **Data types available (from live link inventory):**
  - **Satellite platforms:** INSAT-3A, INSAT-3D, INSAT-3DR, INSAT-3DS, Oceansat-2, Oceansat-3, SARAL-AltiKa, ScatSat-1, plus SPADEX products.
  - **Meteorological products:** GSMaP-ISRO rain, Bayesian MT-SAPHIR rainfall, GPS-derived integrated water vapour, 3D volumetric TERLS DWR product, forecast heavy-rain and cyclone products (`/internal/cyclone`, `/internal/forecast-heavyrain`), cold-wave products.
  - **Oceanographic products:** global ocean surface current, high-resolution sea surface salinity, oceanic eddies detection, sea-ice occurrence probability, ocean subsurface, wave-based renewable energy, indian-mainland coastal product, inland water height, river discharge, soil moisture.
  - **Live / gallery:** `/live/` real-time imagery and `/internal/gallery/*` (current, DWR, ocean, weather) image galleries; `/weather-reports`.
  - **Catalogs:** `/internal/catalog-satellite`, `/internal/catalog-insitu`, `/internal/catalog-radar`.
- **Access mechanism, auth model, and observed status:**
  - Portal is public (HTTP 200). MOSDAC publishes a **documented Data Download API** (`/downloadapi-manual`, HTTP 200). Confirmed model from the manual:
    - A Python client (`mdapi.py` + `config.json`) downloaded from `https://www.mosdac.gov.in/software/mdapi.zip`.
    - Requires a **free MOSDAC account** (username/password in `config.json`) and a `datasetId`; supports `startTime`, `endTime`, `boundingBox`, `count`, and geometry id (`gId`).
    - **Daily limit: 5000 files per user per day.**
  - An **RSS feed** is live at `https://mosdac.gov.in/rss.xml` (HTTP 200, `application/rss+xml`) for announcements/products.
- **Formats:** HDF5 and NetCDF (Level-1/Level-2 satellite products), GeoTIFF, PNG/JPG (imagery and galleries), PDF (reports), RSS/XML (feed).
- **Licensing / cost:** Free after registration; governed by MOSDAC data access and copyright policy pages. Daily download cap of 5000 files/user.
- **WeatherGPT integration:** MOSDAC is the **satellite backbone**: INSAT-3D/3DR/3DS cloud imagery and rainfall products (GSMaP-ISRO, MT-SAPHIR) for "show me the cloud/rain picture" answers and for nowcast context; cyclone and heavy-rain products for disaster features. Integration is via the authenticated `mdapi.py` download client on a schedule into the platform's object store and geo/time-series DB, plus the RSS feed for new-product notifications.

### 4b. ISRO Bhuvan - Indian Geoplatform
- **URL:** `https://bhuvan.nrsc.gov.in` (HTTP 302 -> `https://bhuvan.nrsc.gov.in/ngmaps`, HTTP 200). Operated by the National Remote Sensing Centre (NRSC), ISRO.
- **Data types available:** national geoportal with satellite basemaps, thematic layers (land use/land cover, disaster/flood inundation, rainfall and weather overlays), and disaster-services layers. Serves as an OGC map service provider.
- **Access mechanism, auth model, and observed status:** the map viewer (`/ngmaps`) is public (HTTP 200). The thematic app directory `bhuvan-app1.nrsc.gov.in/2dresources/thematic/` returned **HTTP 403** (directory listing blocked). Bhuvan exposes **WMS/WFS/WCS OGC geoservices** and REST APIs, most of which require **free registration** and an application/API key. No open key-less API confirmed from the sandbox.
- **Formats:** WMS/WMTS/WFS/WCS (OGC), GeoTIFF, KML, GeoJSON, and tiled imagery.
- **Licensing / cost:** Free with registration under NRSC/Bhuvan open-data terms.
- **WeatherGPT integration:** Bhuvan supplies **geospatial basemaps and disaster/flood-inundation layers** for map-based visual answers and for overlaying IMD/INCOIS warnings. Integration via its WMS/WFS services (after registering for an API key) into the platform's mapping layer (Leaflet/Mapbox).

---

## 5. National Centre for Medium Range Weather Forecasting (NCMRWF)

- **URLs:** `https://ncmrwf.gov.in` and `https://www.ncmrwf.gov.in`. **Observed status: HTTP 000 (connection timeout after 30s+)** on both hosts, and also on the resolved IP directly (`http://14.139.63.147/`, HTTP 000). DNS resolves (`ncmrwf.gov.in -> 14.139.63.147`) but no HTTP/HTTPS response was returned to this sandbox. This is a **genuine reachability barrier from the sandbox** (likely geo/IP filtering or the host not accepting connections from this network). Documented as unreachable during this research; content below is from prior public knowledge of NCMRWF, clearly flagged as not freshly probed.
- **Operator:** National Centre for Medium Range Weather Forecasting, an MoES institute, Noida. Runs India's operational global and regional NWP.
- **Data types available (not freshly probed - flagged):** operational NWP model outputs including **NCUM** (NCMRWF Unified Model, global and regional) and the **NCMRWF GFS** deterministic runs, the **NEPS** (NCMRWF Ensemble Prediction System) for probabilistic forecasts, ocean and coupled model products, and reanalysis (IMDAA - Indian Monsoon Data Assimilation and Analysis, a high-resolution regional reanalysis). Products include rainfall, temperature, wind, and pressure fields.
- **Access mechanism / auth model:** NCMRWF distributes gridded model data to registered users and partner agencies; public product imagery is normally on the portal. A live API/status could not be confirmed because the site was unreachable from the sandbox.
- **Formats (typical for NWP):** GRIB2 and NetCDF for model fields; PNG for chart products.
- **Licensing / cost:** Government/research distribution, typically free with registration.
- **WeatherGPT integration:** NCMRWF would provide **indigenous medium-range NWP (NCUM/NEPS) and the IMDAA reanalysis** for historical/climate analytics, giving WeatherGPT an Indian-model alternative to international GFS/ECMWF. Because the host was unreachable here, production integration must be validated on an allow-listed/registered connection; until then, international NWP (see `international_apis_and_nwp.md`) covers the medium-range gap.

---

## 6. Open Government Data Platform India (data.gov.in)

- **URLs:** `https://www.data.gov.in/` (portal, HTTP 200 via curl; the headless browser hit **"Access Denied"** bot protection, screenshot saved). API host: `https://api.data.gov.in`.
- **Operator:** National Informatics Centre (NIC) / MeitY, Government of India. India's open-data catalogue.

### Data types available
- Thousands of datasets; a `title=rainfall` catalogue search returned HTTP 200. Relevant to WeatherGPT: **IMD historical rainfall** (sub-divisional and district monthly/annual rainfall), **rainfall normals and departures**, **temperature normals**, **cyclone/disaster** datasets, and **agriculture** datasets. IMD, MoES, and Ministry of Agriculture are publishing organisations.

### Access mechanism, auth model, and observed status
- **Public REST API with an API-key model, confirmed live:**
  - `https://api.data.gov.in/resource/<resource-id>?api-key=<KEY>&format=json&limit=<n>`.
  - Probing with the well-known public sample key returned **HTTP 429 (Too Many Requests)**, which confirms the endpoint is live and the key model works (the shared sample key is rate-limited). Probing WITHOUT a key returned `{"error": "Authorization field missing"}` (HTTP 400). So: a **free personal API key** (self-service registration on data.gov.in) is required for reliable access; the endpoint itself is open.
- Formats selectable via `format=` param: `json`, `xml`, `csv`.

### Licensing / cost
- National Data Sharing and Accessibility Policy (NDSAP); free, open licence. No monetary cost. Free API key with per-key rate limits.

### WeatherGPT integration
- data.gov.in is the **cleanest open path for historical rainfall and climate normals** (Feature 6, historical/climate analytics) without IP allow-listing. Integration: register a free API key, pull the IMD rainfall/temperature-normals resources as JSON/CSV into the time-series store, and use them to answer "average monsoon rainfall in Rajasthan last year" and trend queries. This is the recommended low-friction Indian data starting point for the prototype.

---

## 7. Coverage matrix rows (append to research_overview.md matrix)

| Source | Type | Data Available | Access / API (observed) | Format | Cost | WeatherGPT Use |
|--------|------|----------------|-------------------------|--------|------|----------------|
| IMD Mausam / City | Indian - Govt | Obs, nowcast, city/district/seasonal forecast, colour-coded warnings, radar, satellite, Agromet | Portal HTTP 200; JSON APIs `current_wx_api.php`/`cityweather.php` HTTP 401 (IP allow-list required) | HTML, JSON, GIF/PNG, PDF, CAP/XML | Free (portal); free+allow-list (API) | Primary authoritative source; alerts + forecasts + RAG grounding |
| IITM Pune (tropmet.res.in) | Indian - Govt (research) | Extended-range (ERPAS), Monsoon Mission seasonal, CCCR climate projections | Main site HTTP 200; sub-portals HTTP 000 from sandbox; registration for bulk | NetCDF, GRIB, PDF | Free (registration) | Extended-range/seasonal horizon + climate analytics (batch) |
| INCOIS | Indian - Govt | Ocean state forecast, high-wave/swell alerts, tsunami (ITEWC), storm surge, PFZ | Portal + service pages HTTP 200; GIS/LAS/tsunami subdomains HTTP 000 from sandbox | NetCDF, JSON/GeoJSON, WMS, text, CAP | Free (registration) | Marine/fisher features + disaster (tsunami/surge/wave) alerts |
| MOSDAC (ISRO/SAC) | Indian - Govt | INSAT-3D/3DR/3DS imagery, GSMaP/MT-SAPHIR rainfall, cyclone/heavy-rain, ocean products | Portal HTTP 200; documented download API (`mdapi.py`, login, 5000 files/day); RSS HTTP 200 | HDF5, NetCDF, GeoTIFF, PNG, RSS | Free (registration) | Satellite backbone: cloud/rain imagery, cyclone tracking, nowcast context |
| ISRO Bhuvan (NRSC) | Indian - Govt | Geoportal basemaps, thematic/disaster/flood layers, OGC geoservices | `/ngmaps` HTTP 200; thematic dir HTTP 403; WMS/WFS need registered API key | WMS/WMTS/WFS/WCS, GeoTIFF, KML | Free (registration) | Map layer + flood-inundation/disaster overlays for visual answers |
| NCMRWF | Indian - Govt | NCUM/GFS NWP, NEPS ensemble, IMDAA reanalysis | HTTP 000 (unreachable from sandbox; DNS resolves) | GRIB2, NetCDF, PNG | Free (registration) | Indigenous medium-range NWP + reanalysis (needs allow-listed connection) |
| data.gov.in (NIC) | Indian - Govt | Historical IMD rainfall, normals, temperature, cyclone/agri datasets | Portal HTTP 200 (browser blocked); API live: HTTP 429 with sample key, 400 without key | JSON, XML, CSV | Free (API key) | Low-friction historical/climate analytics for the prototype |

---

## 8. Key findings and barriers (for the presentation)

1. **The main Indian barrier is access control, not data absence.** IMD's JSON APIs are blocked by **IP allow-listing** (explicit "needs to be whitelisted" message), MOSDAC and Bhuvan and INCOIS bulk services need **free registration/API keys**, and data.gov.in needs a **free API key**. None are paywalls; all are solvable with registration or an institutional MoU. This is a concrete, presentable "data access strategy" slide.
2. **data.gov.in is the best zero-friction start** for historical rainfall/climate (public REST API, free key, JSON/CSV/XML).
3. **MOSDAC has the most developer-friendly bulk mechanism** among the satellite/ocean sources: a documented Python download client with a clear config, auth, and a 5000 files/day quota.
4. **NCMRWF was genuinely unreachable** from the sandbox (HTTP 000, DNS resolves) despite multiple attempts on both hostnames and the raw IP. Its NCUM/NEPS/IMDAA products remain valuable and should be validated from an allow-listed network before relying on them.
5. **Hostname corrections vs the briefing:** IITM is reachable at `tropmet.res.in` (not `iitm.tropmet.res.in`). Several INCOIS/IITM specialist services live on subdomains that did not respond from this sandbox but are publicly documented.
6. **Colour-coded warnings confirmed live** on IMD's district-wise GIS page (Green/Yellow/Orange/Red), directly usable to drive the WeatherGPT alert severity mapping.
