# WeatherGPT Proposed Architecture and Innovation

Synthesis file for SIH26068 "WeatherGPT". This document turns the findings from the five prior research files into a concrete, buildable system design. Every layer, data source, and design choice below is grounded in what was actually probed and documented in:

- [research_overview.md](./research_overview.md) - the problem statement, the 8 key features, the suggested tech stack, evaluation parameters, and use cases.
- [indian_data_sources.md](./indian_data_sources.md) - IMD (JSON API HTTP 401, IP allow-list gated), IITM (extended-range/ERPAS + CCCR climate), INCOIS (ocean/tsunami), MOSDAC (satellite, Python download API, 5000 files/day), Bhuvan (OGC map layers), NCMRWF (unreachable from sandbox), and data.gov.in (free API-key REST for historical rainfall).
- [international_apis_and_nwp.md](./international_apis_and_nwp.md) - Open-Meteo (free, no key, forecast + ERA5 archive + air-quality + marine + flood), GFS via AWS bucket with `.idx` byte-range, ECMWF Open Data, Copernicus CDS/ERA5, commercial APIs, and the key WIS2.0 finding (IMD publishes 201 datasets including official CAP alerts to WMO WIS2.0, reachable via public MQTT Global Brokers on topic `cache/a/wis2/in-imd/data/core/weather/advisories-warnings`).
- [disaster_warning_systems.md](./disaster_warning_systems.md) - the live, open SACHET CAP RSS feed and per-alert CAP 1.2 XML, a captured real CAP sample, the CAP structure, the severity-to-IMD-colour mapping, and the 7-step CAP ingest pipeline; plus Bhuvan disaster layers.
- [existing_projects_and_tech.md](./existing_projects_and_tech.md) - 24 verified GitHub repos (Open-Meteo, Herbie, cfgrib, xarray, langchain, ollama, llama.cpp, AI4Bharat IndicTrans2/Indic-TTS/vistaar-IndicWhisper, Whisper, WMO cap2geojson, NWS-CAP-parser) and the LLM/translation/voice options (Bhashini, AI4Bharat, Whisper, Llama, Gemini with pros and cons).

Writing rule: this document uses hyphens, not long dashes.

---

## 1. Design principles (derived from the research)

1. **Route around access barriers, do not pretend they are not there.** The research proved that IMD's own JSON web APIs (`current_wx_api.php`, `cityweather.php`) return HTTP 401 with an explicit "IP needs to be whitelisted" message, and that NCMRWF and several INCOIS/CWC hosts were unreachable from an ordinary network. The architecture is therefore built on the open paths that were confirmed live: WIS2.0 MQTT Global Brokers for IMD data, the SACHET CAP feed for alerts, Open-Meteo for point forecasts and history, and data.gov.in for historical rainfall.
2. **CAP is the backbone of alerting.** SACHET emits genuine OASIS CAP 1.2, and IMD publishes CAP to WIS2.0. One CAP parser handles every hazard and every issuing authority (IMD, INCOIS, CWC, SDMAs).
3. **The LLM is an orchestrator, not a source of facts.** Every weather number is fetched from an authoritative source at query time (tool-calling) or retrieved from the store (RAG), and answers are source-cited to reduce hallucination.
4. **India-first, offline-aware.** Multilingual and voice use India-first open models (AI4Bharat / Bhashini) so the system can run in-country and degrade gracefully on low-bandwidth rural connections.
5. **The LLM is a swappable component.** Behind the orchestration layer, the reasoning model can be hosted (Gemini) for the prototype or self-hosted (Llama via ollama/llama.cpp) for a production, in-country, cost-controlled deployment.

---

## 2. End-to-end architecture

Five horizontal layers plus cross-cutting infrastructure:

1. **Data ingestion layer** - pulls and subscribes to every confirmed-open source, normalises formats.
2. **Normalised weather data store** - PostgreSQL/PostGIS + TimescaleDB + MongoDB + a vector DB.
3. **LLM orchestration layer** - intent parsing, tool-calling to live data, RAG grounding, source citation.
4. **Multilingual and voice layer** - ASR, translation, TTS via Bhashini / AI4Bharat / Whisper.
5. **Delivery layer** - mobile app, PWA, WebSocket live push, and proactive geo-targeted notifications.

### 2.1 Architecture diagram

```
                              WEATHERGPT END-TO-END ARCHITECTURE

+---------------------------------------------------------------------------------------------+
|  DATA SOURCES (access status observed in the research)                                      |
|                                                                                             |
|  IMD via WMO WIS2.0        SACHET CAP           Open-Meteo         GFS (AWS bucket)          |
|  MQTT Global Brokers       RSS + CAP 1.2 XML    REST JSON          GRIB2 + .idx              |
|  (in-imd, 201 datasets,    (open, HTTP 200,     (open, HTTP 200,   ECMWF Open Data           |
|   CAP alerts, INSAT,        real CAP sample)     no key)           (open GRIB2)              |
|   obs, nowcasts)                                                                            |
|                                                                                             |
|  data.gov.in REST          Copernicus CDS/ERA5  MOSDAC mdapi.py    INCOIS / Bhuvan           |
|  (free API key, rainfall)  (queued, licensed)   (login, 5000/day)  (OGC WMS/WFS, PFZ)       |
|         (IMD direct JSON API = HTTP 401 IP allow-list -> NOT used as a live path)           |
+----------------------------------------+----------------------------------------------------+
                                         |
                                         v
+---------------------------------------------------------------------------------------------+
|  (1) DATA INGESTION LAYER  (Python / FastAPI workers, Airflow schedules, Kafka bus)         |
|                                                                                             |
|  +-----------------+  +------------------+  +-----------------+  +----------------------+    |
|  | WIS2.0 MQTT     |  | SACHET CAP       |  | REST API        |  | GFS / GRIB / NetCDF  |    |
|  | subscriber      |  | poller           |  | pollers         |  | processors           |    |
|  | (paho-mqtt,     |  | (RSS diff by     |  | (Open-Meteo,    |  | (Herbie + cfgrib +   |    |
|  | mqtts:8883      |  | guid -> CAP XML, |  | data.gov.in,    |  | xarray, .idx byte    |    |
|  | everyone:       |  | ecCodes/CAP      |  | NASA POWER)     |  | range over India box)|    |
|  | everyone)       |  | parser)          |  |                 |  |                      |    |
|  +--------+--------+  +---------+--------+  +--------+--------+  +----------+-----------+    |
|           +--------------------+--------------------+---------------------+                 |
|                                         | normalise to common schema                        |
+---------------------------------------------------------------------------------------------+
                                         v
+---------------------------------------------------------------------------------------------+
|  (2) NORMALISED WEATHER DATA STORE                                                          |
|                                                                                             |
|  PostgreSQL + PostGIS      TimescaleDB          MongoDB            Vector DB (pgvector       |
|  (districts, LGD codes,    (time-series obs +   (CAP alerts,       / Chroma / Weaviate)      |
|  polygons, station geo)    forecasts, history)  bulletins, JSON)  (RAG embeddings)          |
|                          Redis cache (hot forecasts, dedup, rate limiting)                  |
+---------------------------------------------------------------------------------------------+
                                         v
+---------------------------------------------------------------------------------------------+
|  (3) LLM ORCHESTRATION LAYER  (LangChain-style agent; Gemini hosted OR Llama self-hosted)   |
|                                                                                             |
|   NLU (intent + entities: location, time, parameter, use-case persona)                      |
|         |                                                                                   |
|         v      tool-calling / function-calling                                              |
|   +-----------------------------------------------------------+                             |
|   | get_forecast() get_current() get_history() get_marine()   |  -> live data fetch         |
|   | get_air_quality() get_flood() get_active_alerts()         |                             |
|   | get_agri_advisory() get_climate_trend()                   |                             |
|   +-----------------------------------------------------------+                             |
|         |                                                                                   |
|         v   RAG retrieval over vector DB (historical, climate, CAP, docs)                   |
|   Answer composer -> source-cited, plain-language, persona-tuned                            |
+---------------------------------------------------------------------------------------------+
                                         v
+---------------------------------------------------------------------------------------------+
|  (4) MULTILINGUAL + VOICE LAYER                                                             |
|   ASR: IndicWhisper (AI4Bharat) / Whisper fallback / Bhashini ASR                           |
|   MT:  IndicTrans2 (self-host) / Bhashini NMT  (CAP life-safety wording kept verbatim)      |
|   TTS: Indic-TTS (AI4Bharat) / Bhashini TTS                                                 |
+---------------------------------------------------------------------------------------------+
                                         v
+---------------------------------------------------------------------------------------------+
|  (5) DELIVERY LAYER                                                                         |
|   Mobile app (React Native / Flutter) + PWA  |  WebSocket live updates  |  Push notifications|
|   Offline cache (last forecast + active alerts)  |  Voice call / TTS for low-literacy users  |
|                                                                                             |
|   PROACTIVE ALERT ENGINE: new CAP -> parse -> geo-match (PostGIS point-in-polygon / LGD      |
|   code) against subscribed users -> localise -> push (defers to cell broadcast for imminent |
|   life-safety, echoes official wording)                                                     |
+---------------------------------------------------------------------------------------------+

Cross-cutting: Docker + Kubernetes (auto-scale on severe-weather spikes), Prometheus + Grafana
+ ELK for observability, API gateway + auth, CI/CD.
```

### 2.2 Data flow, conversational query (example)

A commuter in Delhi asks in Hindi "Kya aaj barish hogi?" (use case 6.6 in research_overview.md):

1. **Delivery layer** captures text or voice. If voice, **multilingual+voice layer** runs IndicWhisper ASR to transcribe.
2. **MT** translates the Hindi query to English for the LLM (IndicTrans2 or Bhashini).
3. **LLM orchestration** classifies intent = current/short-range precipitation, entity location = Delhi, time = today.
4. The agent calls `get_forecast(lat=28.61, lon=77.21)`. The tool reads Redis cache first; on miss it calls Open-Meteo `/v1/forecast` (confirmed HTTP 200, no key) and, where WIS2.0 IMD nowcast data is present in the store, prefers the authoritative IMD value.
5. The **answer composer** produces a plain-language answer with a source tag ("source: Open-Meteo / IMD").
6. **MT** translates back to Hindi; **TTS** (Indic-TTS or Bhashini) synthesises speech if the session is voice.
7. **Delivery** returns the answer over WebSocket / push.

### 2.3 Data flow, proactive alert (example)

A cyclone warning for coastal Odisha (use case 6.3):

1. **WIS2.0 MQTT subscriber** receives a notification on `cache/a/wis2/in-imd/data/core/weather/advisories-warnings`, or the **SACHET CAP poller** sees a new `<guid>` in `rss_india.xml`.
2. The worker downloads the CAP 1.2 XML (`FetchXMLFile?identifier=...`) and the polygon XML, parses `event`, `severity`/`urgency`/`certainty`, `effective`/`expires`, `headline`/`instruction`, and the `<area>` polygon + LGD district code (per the captured CAP sample in disaster_warning_systems.md).
3. The alert is stored in MongoDB and its polygon indexed in PostGIS.
4. The **proactive alert engine** geo-matches the polygon against subscribed users (point-in-polygon or LGD district code = 321-style match).
5. Severity maps to the IMD colour band (Extreme/Immediate -> Red, Severe -> Orange, Moderate -> Yellow, Minor/Past -> Green).
6. The message is localised to each user's language (keeping official CAP wording verbatim for life safety) and pushed. For imminent life-threatening events the app echoes and defers to the official cell-broadcast/SMS message rather than paraphrasing.

---

## 3. The 8 key features: implementation and data source mapping

Each of the eight features from research_overview.md is mapped to a concrete implementation and the specific, confirmed-open data source that powers it.

| # | Feature | Implementation | Primary data source (observed status) | Fallback / complement |
|---|---------|----------------|----------------------------------------|-----------------------|
| 1 | Natural language weather queries | NLU intent + entity extraction in the LLM orchestration layer; agent tool-calling to `get_current`/`get_forecast`; source-cited answer composer | Open-Meteo `/v1/forecast` (HTTP 200, no key); IMD obs/nowcasts via WIS2.0 MQTT (`in-imd` topics) | Commercial APIs (WeatherAPI.com large free quota) for redundancy |
| 2 | Multilingual support | IndicTrans2 (all 22 scheduled languages, AI4Bharat) or Bhashini NMT in the multilingual layer; per-language `<info>` blocks reused directly from CAP where present | AI4Bharat IndicTrans2 (repo verified); Bhashini ULCA API (site HTTP 200) | Google Gemini native multilingual for the prototype |
| 3 | Real-time alerts and warnings | Event-driven proactive alert engine; CAP ingest (WIS2.0 push + SACHET poll), parse, geo-match, colour-map, push | SACHET CAP RSS + CAP 1.2 XML (HTTP 200, live, real sample captured); WIS2.0 `in-imd/.../advisories-warnings` MQTT | IMD district-wise colour-coded GIS warning page (HTTP 200) for UI colour band |
| 4 | Location-specific forecasts | Point-to-grid resolution (NWS-style pattern), tool-calling per lat/lon; custom NWP microservice for hyperlocal, optional WRF downscaling | Open-Meteo (nowcast to 16 days, HTTP 200); GFS from AWS bucket (`.idx` byte-range over India box); ECMWF Open Data | IITM ERPAS for week-2 to week-4 extended range; NCMRWF NCUM when allow-listed |
| 5 | Voice-based interaction | ASR on query intake, TTS on response, in the multilingual+voice layer; voice-call delivery for low-literacy users | AI4Bharat IndicWhisper (vistaar repo) ASR; Indic-TTS output | OpenAI Whisper fallback for code-mixed/less-covered languages; Bhashini ASR/TTS managed option |
| 6 | Historical data and climate analytics | RAG over a curated historical/climate store; `get_history`/`get_climate_trend` tools; trend and anomaly pre-computation | data.gov.in REST API (free key, IMD rainfall/normals, JSON/CSV); Open-Meteo ERA5 archive (HTTP 200, back to 1940) | Copernicus CDS/ERA5 (queued, cache offline) for bulk gridded trends; IITM CCCR climate projections (batch) |
| 7 | Disaster management integration | Single CAP pipeline covering IMD (RSMC cyclone), INCOIS (tsunami/high-wave), CWC (flood), SDMAs; Bhuvan map overlays behind alerts | SACHET CAP feed (one feed aggregates all agencies, HTTP 200); WIS2.0 maritime-safety-information topic | Bhuvan Disaster Services OGC layers (flood inundation, forest fire) for situational awareness |
| 8 | Agriculture-specific advisories | `get_agri_advisory` tool combining forecast + soil-moisture/ET; crop-weather rules; persona-tuned answers for farmers | Open-Meteo soil-moisture/evapotranspiration variables; NASA POWER (solar/ET/temperature, HTTP 200) | IMD Agromet (DAMS/Meghdoot) advisories when allow-listed; Tomorrow.io agri indices as premium add-on |

---

## 4. Mapping to the suggested technology stack

The stack below maps the problem statement's suggested technologies (research_overview.md section 4) to concrete choices grounded in the verified GitHub tooling (existing_projects_and_tech.md).

| Layer | Suggested (problem statement) | Chosen for WeatherGPT | Grounding |
|-------|-------------------------------|------------------------|-----------|
| Frontend / mobile | React Native / Flutter, PWA | React Native app + PWA; offline cache of last forecast + active alerts | Low-end smartphone target for rural India |
| Real-time transport | MQTT / WIS2.0 / WebSocket | `paho-mqtt` subscriber to WIS2.0 Global Brokers (mqtts:8883, `everyone:everyone`); WebSocket for live app updates | WIS2.0 `in-imd` 201 datasets confirmed via GDC probe |
| Voice ASR/TTS | Bhashini, Vakyansh, AI4Bharat | IndicWhisper (ASR) + Indic-TTS (out), Bhashini as managed option, Whisper fallback | AI4Bharat repos verified; Vakyansh candidate was 404 and dropped |
| LLM / NLU | GPT-4o, Gemini, Llama/Mistral; LangChain/LlamaIndex | LangChain-style orchestration; Gemini for prototype, Llama (ollama/llama.cpp) for in-country production | langchain 145k stars, ollama 179k, llama.cpp 126k verified |
| RAG / vector store | Pinecone, Weaviate, Chroma, pgvector | pgvector (co-located with PostgreSQL) for the prototype; Weaviate/Chroma optional at scale | Keeps the store count low for the MVP |
| Backend | Python (FastAPI/Django), Node.js, microservices | Python + FastAPI microservices; Node.js for the WebSocket gateway | Matches the Python weather-tooling ecosystem |
| Data ingestion | Kafka/Kinesis, Airflow, cfgrib/xarray/netCDF4 | Kafka bus, Airflow schedules, Herbie + cfgrib + xarray for GRIB2/NetCDF | Herbie 785, cfgrib 460, xarray 4192 stars verified |
| Database | PostgreSQL/PostGIS, TimescaleDB, Redis, MongoDB | All four: PostGIS (geo + LGD polygons), TimescaleDB (time-series), Redis (cache/dedup), MongoDB (CAP/bulletins) | Matches CAP polygon geo-matching + time-series obs needs |
| Geospatial | GDAL, Rasterio, Leaflet/Mapbox | GDAL/Rasterio for raster; Leaflet/Mapbox for maps; WMO cap2geojson for CAP polygons | cap2geojson (WMO) verified |
| Cloud / infra | AWS/GCP/Azure, Kubernetes, auto-scale | Kubernetes with auto-scaling on severe-weather demand spikes | Load spikes during cyclones/floods |
| Observability | Prometheus, Grafana, ELK | Prometheus + Grafana + ELK (mirrors the wis2box ops stack) | wis2box internal stack as reference |
| Translation | Bhashini, Google Translate, IndicTrans2 | IndicTrans2 (self-host) or Bhashini NMT | IndicTrans2 verified (466 stars) |

---

## 5. Innovation and differentiation

What makes WeatherGPT better than the static bulletins, websites, and single-source weather apps that exist today. Each point is grounded in a concrete research finding.

1. **Agentic tool-use over live IMD + GFS data, not a static chatbot.** The LLM does not "know" the weather; it calls tools (`get_forecast`, `get_active_alerts`, `get_climate_trend`) that fetch authoritative data at query time from WIS2.0 IMD feeds, Open-Meteo, and a GFS microservice. This is a genuine agent, not a wrapper around a single API.
2. **CAP-driven proactive, geo-targeted alerts.** Because SACHET emits real CAP 1.2 with polygon geometry and LGD district codes (a real sample was captured), WeatherGPT can push alerts to exactly the users inside an affected polygon and explain them conversationally ("what does this Orange cyclone warning mean and what should I do"), rather than blasting a generic message. One CAP pipeline covers IMD, INCOIS, CWC, and every SDMA.
3. **RAG over historical and climate archives.** data.gov.in rainfall/normals and the Open-Meteo ERA5 archive (back to 1940) plus IITM CCCR projections back grounded answers to "how has monsoon rainfall changed over 20 years", with trend computation rather than a canned response.
4. **Hyperlocal, per-use-case advisories.** The same forecast is re-expressed per persona: a farmer gets spray/sowing guidance (Open-Meteo soil-moisture + NASA POWER ET), a fisherman gets sea-safety (INCOIS high-wave via CAP + Open-Meteo marine), a pilot/dispatcher gets visibility nowcasts, a district collector gets evacuation-relevant cyclone detail.
5. **Offline and low-bandwidth voice for rural users.** India-first ASR/TTS (IndicWhisper, Indic-TTS) and an offline cache of the last forecast and active alerts mean the app degrades gracefully on poor rural connections, and voice serves low-literacy users. Self-hosted models (Llama via llama.cpp, AI4Bharat) keep it working in-country without per-call cloud cost.
6. **Source-cited answers to reduce hallucination.** Every weather number carries a source tag and traces to an authoritative feed; the LLM is guard-railed to answer only from fetched/retrieved data. For life-safety CAP messages the official wording is preserved verbatim.
7. **Decision-support, not just data.** WeatherGPT converts meteorology into actions (postpone the pesticide spray, do not go to sea today, evacuate low-lying areas), which is the gap the problem statement identifies in today's static bulletins.
8. **Standards-based and interoperable.** Building on WIS2.0 MQTT and CAP means WeatherGPT interoperates with the WMO ecosystem and India's SACHET, and reuses open tooling (WMO cap2geojson, ecCodes, cfgrib), rather than a proprietary silo.

---

## 6. Data integration feasibility (honest open vs restricted summary)

This is the "data access strategy" story. The research proved that the main Indian barrier is access control, not data absence, and that every barrier has an open fallback.

### 6.1 Open and confirmed live (build on these now)

| Source | Why it is usable now |
|--------|----------------------|
| WIS2.0 MQTT Global Brokers (`in-imd`) | 201 IMD datasets incl. official CAP alerts, INSAT imagery, SYNOP/TEMP obs, nowcasts; anonymous `everyone:everyone` credentials; bypasses the IMD web-API barrier entirely |
| SACHET CAP feed | RSS index + per-alert CAP 1.2 XML both HTTP 200, real sample captured; aggregates IMD, INCOIS, CWC, SDMA into one open stream |
| Open-Meteo (forecast/archive/air-quality/marine/flood) | HTTP 200, no key, full India coverage, one JSON schema; ideal MVP and production fallback |
| GFS (AWS `noaa-gfs-bdp-pds`) + ECMWF Open Data | HTTP 200, no credentials; raw GRIB2 for a custom hyperlocal microservice |
| data.gov.in REST API | Live (HTTP 429 with sample key confirms endpoint), free personal key; cleanest historical-rainfall path |
| NASA POWER | HTTP 200, no key; long-run solar/ET/temperature for agriculture |

### 6.2 Restricted or gated (need registration / MoU / allow-listing)

| Source | Barrier observed | Fallback strategy |
|--------|------------------|-------------------|
| IMD direct JSON APIs (`current_wx_api.php`, `cityweather.php`) | HTTP 401, explicit "IP needs to be whitelisted"; adding referer/params did not help | Get the same IMD data via WIS2.0 MQTT and SACHET CAP (open); request IP allow-listing / a data MoU for production |
| MOSDAC satellite download | Free account + `mdapi.py` client, 5000 files/day cap | Use INSAT imagery already published on WIS2.0 (`in-imd/.../insat-3dr/imager`); register a MOSDAC account for bulk |
| Bhuvan OGC layers | `/ngmaps` open (HTTP 200) but WMS/WFS need a registered API key; thematic dir HTTP 403 | Register for a free Bhuvan API key; use for map overlays only, not critical path |
| Copernicus CDS / ERA5 | Free but requires CDS key and queued async jobs (HTTP 202) | Use Open-Meteo ERA5 archive for interactive point history; run CDS offline/batch for bulk gridded trends |
| IITM ERPAS / CCCR, INCOIS GIS/LAS/tsunami subdomains | Main sites HTTP 200 but specialist subdomains HTTP 000 from an ordinary network; registration for bulk | Batch download after registration; consume INCOIS alerts via SACHET CAP instead of scraping subdomains |
| NCMRWF (NCUM/NEPS/IMDAA) | HTTP 000, genuinely unreachable from the sandbox (DNS resolves) | Validate from an allow-listed/registered connection; until then international NWP (GFS/ECMWF) covers medium range |
| Commercial APIs (OWM, WeatherAPI, Tomorrow.io, Visual Crossing) | HTTP 401 without key (auth confirmed live); metering/quotas | Use as redundancy/premium; WeatherAPI.com large free tier good for MVP |

**Bottom line for the pitch:** WeatherGPT can be built end-to-end today entirely on confirmed-open sources (WIS2.0 + SACHET + Open-Meteo + GFS + data.gov.in + NASA POWER). Restricted Indian sources add authority and depth and are unlocked by free registration or an institutional MoU, not by paying a paywall.

---

## 7. Risk and mitigation

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| IMD IP allow-listing not granted in time | High (observed 401) | Medium | Ship on WIS2.0 + SACHET (open) from day one; treat direct API as a later authority upgrade |
| A single Global Broker goes down | Medium | High (alerts) | Subscribe to multiple brokers (CMA, Meteo-France, INMET, NOAA-NWS) for redundancy; fall back to SACHET RSS poll |
| LLM hallucinates a weather value | Medium | High (trust) | Tool-calling only, source-cited answers, guardrails, verbatim CAP wording for life safety |
| Indic-language ASR/TTS quality on dialects | Medium | Medium | IndicWhisper primary, Whisper fallback; keep text channel; human-reviewed templates for critical alerts |
| Load spike during a cyclone or flood | High | High | Kubernetes auto-scaling, Redis caching of hot forecasts, precomputed alert payloads |
| Rural low-bandwidth / no connectivity | High | Medium | Offline cache of last forecast + active alerts; lightweight payloads; SMS/cell-broadcast echo for life safety |
| CDS/commercial quota or cost blowout | Medium | Medium | Cache climate normals offline; aggressive Redis caching; commercial APIs only as redundancy |
| NCMRWF unreachable in production | Medium | Low | International NWP (GFS/ECMWF) covers the gap; validate NCMRWF on an allow-listed link before depending on it |

---

## 8. Evaluation-parameter alignment

Mapping the design to the SIH26068 evaluation parameters (research_overview.md section 5).

| Evaluation parameter | How the design scores it |
|----------------------|---------------------------|
| Accuracy and reliability | Authoritative sources (IMD via WIS2.0, official CAP), tool-calling instead of model recall, source-cited answers, verbatim life-safety wording, redundant brokers/APIs |
| Multilingual and voice | IndicTrans2 across all 22 scheduled languages, IndicWhisper ASR + Indic-TTS, Bhashini managed option, code-mixed handling via Whisper fallback, per-language CAP `<info>` reuse |
| Real-time performance and latency | WIS2.0 MQTT push (lower latency than polling), Redis hot-cache for sub-3-5s answers, WebSocket delivery, precomputed alert payloads |
| Data integration breadth | IMD + INCOIS + CWC + SDMA (via CAP) + Open-Meteo + GFS + ECMWF + data.gov.in + NASA POWER; nowcast to seasonal horizons; district and polygon granularity |
| User experience and accessibility | Conversational plain-language answers, voice for low-literacy users, offline/degraded mode, persona-tuned advisories, colour-coded severity UI |
| Innovation and differentiation | Agentic tool-use, CAP-driven geo-targeted proactive alerts, RAG over climate archives, per-use-case decision support, standards-based WIS2.0/CAP interoperability |
| Scalability and architecture | Microservices on Kubernetes with auto-scaling, Kafka streaming, modular swappable LLM, four-store data layer sized to workload, reuse of verified open-source components |
| Social impact and reach | Serves farmers, fishermen, coastal and rural communities in their languages by voice; timely geo-targeted alerts save lives; aligns with Digital India and open-data goals |

---

## 9. Build sequence (recommended)

1. **MVP on open sources:** Open-Meteo tool-calling + LLM orchestration + SACHET CAP poller + a basic React Native/PWA client. No credentials needed; fully demoable.
2. **Add real-time push:** WIS2.0 MQTT subscriber to a Global Broker for IMD CAP + obs; geo-matching in PostGIS; proactive notifications.
3. **Add multilingual + voice:** IndicTrans2 + IndicWhisper + Indic-TTS (or Bhashini); localise CAP alerts.
4. **Add depth:** GFS/ECMWF custom NWP microservice (Herbie + cfgrib), data.gov.in + ERA5 historical store with RAG, agriculture and marine advisory tools.
5. **Harden for production:** Kubernetes auto-scaling, observability, self-hosted Llama option, register for IMD allow-listing / MOSDAC / Bhuvan / CDS keys to add authority and satellite/climate depth.
