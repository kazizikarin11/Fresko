# WeatherGPT - SIH Presentation / Pitch Deck Outline

Structured, slide-by-slide outline for the SIH26068 "WeatherGPT" presentation. This is the 7th and final research file (see the index in [research_overview.md](./research_overview.md)). It maps the findings from the six research documents onto a typical SIH pitch flow. Every claim below traces to something actually probed or documented in:

- [research_overview.md](./research_overview.md) - problem statement, the 8 key features, suggested tech stack, evaluation parameters, use cases.
- [indian_data_sources.md](./indian_data_sources.md) - IMD, IITM, INCOIS, MOSDAC, Bhuvan, NCMRWF, data.gov.in (with live-probed HTTP statuses).
- [international_apis_and_nwp.md](./international_apis_and_nwp.md) - Open-Meteo, commercial APIs, GFS, ECMWF, Copernicus/ERA5, NASA POWER, and the WMO WIS2.0 / MQTT finding.
- [disaster_warning_systems.md](./disaster_warning_systems.md) - NDMA/SACHET CAP feed, a real captured CAP 1.2 alert, INCOIS, RSMC, CWC, Bhuvan, the CAP protocol, and the 7-step ingest pipeline.
- [existing_projects_and_tech.md](./existing_projects_and_tech.md) - verified GitHub repos and the LLM / translation / voice options (Bhashini, AI4Bharat, Whisper, Llama, Gemini).
- [architecture_and_innovation.md](./architecture_and_innovation.md) - end-to-end architecture, feature-to-data-source mapping, 8 innovation points, risk table, build sequence.

Writing rule: this document uses plain hyphens, not long dashes, to match the other files.

---

## How to use this outline

- Target: a 16-slide deck for a roughly 8 to 10 minute pitch plus a live demo, sized to the typical SIH grand-finale format.
- Each slide below has: a **Title**, **Key points** (the bullets to put on the slide), and **Speaker notes** (what the presenter says, kept concise).
- The four "flagship" findings to hammer repeatedly: (1) the IMD IP-allow-list barrier vs the WIS2.0 MQTT public-broker workaround; (2) the live, open SACHET CAP feed with a real captured CAP 1.2 sample; (3) the fact that WeatherGPT is buildable end-to-end today on confirmed-open sources; (4) agentic tool-calling instead of a static chatbot.
- Presenter split suggestion: one presenter drives the problem/impact/solution story (slides 1-6), a second drives the technical depth (slides 7-12), a third drives feasibility/impact/close (slides 13-16). Adjust to team size.

---

## Slide 1: Title

**Key points**
- WeatherGPT - Conversational AI for Weather Forecasting, Alerts, and Climate Information.
- SIH 2026 - Problem Statement SIH26068 - Software - Disaster Management.
- Ministry of Earth Sciences (MoES) / India Meteorological Department (IMD).
- Team name, team members, institution, and the problem statement ID prominently displayed.

**Speaker notes**
Open with one line the judges remember: "India has world-class weather data. Most Indians still cannot understand it in time to act. WeatherGPT turns that data into a conversation, in your language, by voice, before the storm hits." State the problem statement ID (SIH26068) and that it is a Ministry of Earth Sciences / IMD problem under the Disaster Management theme. Keep this to about 20 seconds and move on.

---

## Slide 2: The Problem

**Key points**
- India faces cyclones, monsoon floods, heatwaves, droughts, and coastal hazards every year.
- Weather information today is delivered as static bulletins, websites, and apps full of technical meteorological jargon.
- Users must interpret the data themselves - a barrier for farmers, fishermen, elderly, and low-literacy and rural populations.
- Information is mostly English/Hindi text; limited voice; not personalised to who is asking or where they are.

**Speaker notes**
Frame the gap the problem statement itself identifies: the data exists, but it is locked inside bulletins and dashboards that assume the reader is a meteorologist. A farmer in Maharashtra, a fisherman in Kerala, or a district collector in Odisha should not need to decode a synoptic chart to decide whether to spray a crop, go to sea, or evacuate. The problem is a last-mile comprehension and delivery problem, not a data-availability problem. That reframing sets up our whole solution.

---

## Slide 3: Why It Matters - Impact and Stakes

**Key points**
- Lives: timely, geo-targeted cyclone, flood, and tsunami warnings save lives (use case 6.3 - district collector evacuating low-lying areas).
- Livelihoods: farmers optimise spraying, sowing, and irrigation; fishermen avoid unsafe seas (use cases 6.1 and 6.7).
- Reach: the primary weather-information audience in India is rural and agrarian - exactly the group least served by jargon-heavy English dashboards.
- Alignment: supports Digital India, Aatmanirbhar Bharat, and open-data goals (evaluation parameter 5.8, social impact).

**Speaker notes**
Make it concrete with the research use cases: a farmer told to postpone a pesticide spray before rain saves input cost and crop; a fisherman warned of high waves avoids a capsize; a collector who gets a 48-hour cyclone lead time evacuates in time. These are drawn straight from the seven use cases in research_overview.md. Tie it to social impact, which is an explicit SIH evaluation parameter - the people who benefit most are farmers, fishermen, and coastal and tribal communities.

---

## Slide 4: What Exists Today - The Gaps

**Key points**
- IMD Mausam portal, SACHET, INCOIS, CWC, and various apps exist and are authoritative - but each is a separate silo with its own format.
- Existing weather chatbots are typically thin wrappers over one API and often "hallucinate" numbers.
- IMD's own public JSON web APIs are access-restricted: probed `current_wx_api.php` and `cityweather.php` both returned HTTP 401 with the body "Your IP/Domain needs to be whitelisted".
- Little to no true multilingual + voice interaction, and little proactive, per-user geo-targeting.

**Speaker notes**
Be honest and specific - it earns credibility. During our research we probed IMD's public APIs and got a hard HTTP 401 saying our IP needs to be whitelisted (indian_data_sources.md). Many builders stop here and assume IMD data is closed. It is not; the access path is just different, which is our first differentiator on the next slides. Also call out that most "weather GPT" demos are single-API wrappers that make up numbers - we deliberately do not do that.

---

## Slide 5: Our Solution - WeatherGPT in One Line

**Key points**
- A conversational, multilingual, voice-enabled AI that answers weather, climate, and disaster questions in plain language and pushes proactive geo-targeted alerts.
- The LLM is an orchestrator, not the source of facts: it calls tools that fetch authoritative live data at query time, and every answer is source-cited.
- Built on confirmed-open Indian and international feeds, so it is demoable today with no gated credentials.
- Decision-support, not just data: it tells you what to do (postpone the spray, do not go to sea, evacuate), in your language, by text or voice.

**Speaker notes**
State the thesis crisply. WeatherGPT is not a chatbot that "knows" the weather - it is an agent that fetches the weather from authoritative sources and explains it. Emphasise the three pillars judges care about: authoritative and non-hallucinating (tool-calling + citations), inclusive (multilingual + voice + offline), and proactive (CAP-driven alerts). Everything after this slide is evidence for these claims.

---

## Slide 6: The 8 Key Features

**Key points**
- 1) Natural-language weather queries; 2) Multilingual support (22 scheduled languages); 3) Real-time alerts and warnings.
- 4) Location-specific forecasts (nowcast to seasonal); 5) Voice input and output; 6) Historical data and climate analytics.
- 7) Integration with disaster-management systems (NDMA/SACHET, INCOIS, CWC); 8) Agriculture-specific advisories.
- Each feature is mapped to a concrete, confirmed-open data source (detail on the architecture and data-source slides).

**Speaker notes**
This slide shows we cover 100 percent of the problem statement's mandated features - do not dwell, just show the full set so judges can tick the box, and promise that the next slides prove each one is powered by a real, reachable data source (the mapping table in architecture_and_innovation.md section 3). Point out that we do not treat these as eight separate apps: they share one data layer, one LLM orchestrator, and one alert pipeline.

---

## Slide 7: System Architecture

**Key points**
- Five layers: (1) Data ingestion, (2) Normalised data store, (3) LLM orchestration, (4) Multilingual + voice, (5) Delivery.
- Ingestion: WIS2.0 MQTT subscriber, SACHET CAP poller, REST pollers (Open-Meteo, data.gov.in, NASA POWER), GFS/GRIB processors.
- Store: PostgreSQL/PostGIS (polygons, LGD codes), TimescaleDB (time-series), MongoDB (CAP/bulletins), vector DB (RAG), Redis (cache).
- Orchestration: NLU -> tool-calling (get_forecast, get_active_alerts, get_climate_trend, get_agri_advisory, ...) -> RAG grounding -> source-cited answer.
- Delivery: React Native app + PWA, WebSocket live push, and a proactive geo-targeted alert engine.

**Speaker notes**
Walk the diagram from architecture_and_innovation.md section 2 top-to-bottom in about 45 seconds. The one sentence to land: "The LLM never invents a number - it calls a tool that fetches it from an authoritative feed, or retrieves it from our store, and cites the source." Note the cross-cutting infra (Kubernetes auto-scaling, Prometheus/Grafana/ELK) so scalability is visibly designed in, not bolted on. Keep it high-level; the two data-flow examples come next.

---

## Slide 8: Data Flow - Two Live Examples

**Key points**
- Conversational query (Hindi): "Kya aaj barish hogi?" -> ASR (IndicWhisper) -> translate -> LLM intent (precip, Delhi, today) -> get_forecast() calls Open-Meteo (HTTP 200, no key) / prefers IMD via WIS2.0 -> answer with source tag -> translate back -> TTS.
- Proactive alert (cyclone, coastal Odisha): WIS2.0 MQTT push or SACHET RSS new-guid -> download CAP 1.2 XML -> parse severity/urgency + polygon + LGD code -> PostGIS geo-match to subscribed users -> map to IMD colour band -> localise and push.
- Both paths run on sources we confirmed live during research.

**Speaker notes**
Two short stories bring the architecture to life (from architecture_and_innovation.md sections 2.2 and 2.3). The query path shows tool-calling and citations; the alert path shows CAP-driven geo-targeting. Emphasise the alert path defers to and echoes the official cell-broadcast/SMS wording for imminent life-safety events rather than paraphrasing - a trust and safety design choice. If doing a live demo, this is the slide to demo against.

---

## Slide 9: Data Sources - Open vs Gated, and Our Access Strategy

**Key points**
- Confirmed open and live (build now): WIS2.0 MQTT Global Brokers for IMD; SACHET CAP feed; Open-Meteo; GFS (AWS bucket) + ECMWF Open Data; data.gov.in REST; NASA POWER.
- Gated / restricted (unlock later): IMD direct JSON APIs (HTTP 401, IP allow-list), MOSDAC (free account, 5000 files/day), Bhuvan OGC layers (free API key), Copernicus CDS/ERA5 (queued), NCMRWF (unreachable from an ordinary network).
- Strategy: route around barriers - get IMD data via WIS2.0 and SACHET (both open) now; request IMD IP allow-listing / a data MoU as a later authority upgrade.
- Bottom line: the main Indian barrier is access control, not data absence, and every barrier has a confirmed-open fallback.

**Speaker notes**
This is the slide that separates us from teams who only read documentation. We probed everything live (statuses in indian_data_sources.md and international_apis_and_nwp.md). The honest open-vs-gated table is in architecture_and_innovation.md section 6. Deliver the punchline: "We do not need to wait for anyone's permission to build this - it runs end-to-end today on WIS2.0, SACHET, Open-Meteo, GFS, data.gov.in, and NASA POWER. Gated sources add authority and depth and are unlocked by free registration or an MoU, not by a paywall."

---

## Slide 10: The Flagship Finding - WIS2.0 Solves the IMD Access Problem

**Key points**
- Problem: IMD's public web APIs return HTTP 401 ("IP needs to be whitelisted") - a wall for most developers.
- Discovery: IMD already publishes real-time data to the WMO WIS2.0 network. The Global Discovery Catalogue returned 201 datasets for centre id `in-imd`.
- Those datasets include official CAP alerts, INSAT-3DR/3DS imagery, SYNOP/TEMP/ship observations, nowcasts, and medium-range and seasonal forecasts.
- Access is via public MQTT Global Brokers (port 8883, MQTTS, anonymous `everyone:everyone`) on topic `cache/a/wis2/in-imd/data/core/weather/advisories-warnings` - no IMD endpoint hit directly, and it maps 1:1 to the problem statement's MQTT/WIS2.0 tech-stack requirement.

**Speaker notes**
This is the single most important technical slide - spend real time here. The problem statement explicitly lists MQTT/WIS2.0 in its tech stack, and we found exactly why: IMD's own web APIs are gated, but IMD re-broadcasts authoritative data, including official CAP alerts, onto WIS2.0 Global Brokers with anonymous credentials (international_apis_and_nwp.md section 9). We confirmed 201 in-imd datasets via the live Discovery Catalogue. This is more robust than scraping IMD, because notifications and cached data are mirrored across multiple national brokers (China, France, Brazil, NOAA), giving redundancy for free.

---

## Slide 11: The Flagship Finding - Live, Open SACHET CAP Alerts

**Key points**
- India's official public alert path is not a locked-down API - it is the SACHET CAP feed, and it is live and open (HTTP 200).
- All-India RSS index + per-alert CAP 1.2 XML both reachable with no allow-listing; we captured a real CAP 1.2 alert (a Purulia, West Bengal thunderstorm-lightning warning).
- One feed aggregates many agencies: IMD (via RSMC for cyclones), CWC (floods), INCOIS (ocean/tsunami), and every State DMA - so we integrate once, not per-agency.
- CAP carries polygon geometry + LGD district codes and a severity/urgency/certainty trio that maps cleanly onto IMD's Green/Yellow/Orange/Red colour bands.

**Speaker notes**
Show the captured CAP XML snippet (from disaster_warning_systems.md) on screen - a real alert with `en-IN` language, an LGD district geocode (321 for Puruliya), and a Polygon URL for geo-fencing. This is proof, not a mock-up. Explain the leverage: because SACHET normalises IMD, CWC, INCOIS, and SDMA alerts into one CAP schema, our single CAP parser covers most of Feature 7. Mention the two ingest channels - pull (SACHET RSS, diff by guid) and push (WIS2.0 MQTT, lower latency) - and the 7-step pipeline: ingest, fetch/validate, parse, geo-match, localise, disseminate, lifecycle.

---

## Slide 12: Innovation and Differentiators

**Key points**
- Agentic tool-use over live IMD + GFS data, not a static chatbot - the LLM fetches and cites, it does not recall.
- CAP-driven proactive, geo-targeted alerts - push to exactly the users inside an affected polygon and explain the alert conversationally.
- RAG over historical/climate archives (data.gov.in rainfall + Open-Meteo ERA5 back to 1940 + IITM CCCR) for real trend answers, not canned text.
- Multilingual + voice via India-first open models (AI4Bharat IndicWhisper/IndicTrans2/Indic-TTS, Bhashini), offline-aware for rural low-bandwidth use.
- Source-cited answers to reduce hallucination; verbatim official wording for life-safety alerts; standards-based (WIS2.0 + CAP) so it interoperates with WMO and SACHET.

**Speaker notes**
These are the eight innovation points from architecture_and_innovation.md section 5, compressed. The two that judges remember: (1) it is a genuine agent that grounds every number in an authoritative feed and cites it - no hallucinated weather; (2) CAP polygons + LGD codes let us do true per-user geo-targeting and then explain "what does this Orange cyclone warning mean and what should I do." Also stress decision-support: we convert meteorology into actions, which is precisely the gap the problem statement names. Innovation is an explicit evaluation parameter (5.6).

---

## Slide 13: Technology Stack

**Key points**
- Frontend: React Native app + PWA, offline cache of last forecast and active alerts (low-end rural smartphones).
- Real-time: paho-mqtt WIS2.0 subscriber (MQTTS:8883) + WebSocket live app updates.
- LLM / orchestration: LangChain-style tool-calling + RAG; Gemini for the prototype, self-hosted Llama (ollama / llama.cpp) for in-country production - the LLM is a swappable component.
- Multilingual + voice: IndicWhisper (ASR) + IndicTrans2 (MT) + Indic-TTS, with Bhashini as a managed option and Whisper as a fallback.
- Data engineering: Kafka + Airflow; Herbie + cfgrib + xarray for GRIB2/NetCDF; PostGIS + TimescaleDB + MongoDB + pgvector + Redis; WMO cap2geojson for CAP polygons.
- Infra: Docker + Kubernetes (auto-scale on severe-weather spikes), Prometheus + Grafana + ELK.

**Speaker notes**
Map each choice back to the problem statement's suggested stack (research_overview.md section 4) and to verified open-source tooling (existing_projects_and_tech.md) - every library named here is a real, star-counted GitHub repo we checked resolves. Emphasise the swappable LLM: Gemini gets us a fast, strong multilingual prototype for the finale, while a self-hosted Llama path keeps a government deployment in-country and cost-controlled. Do not read the whole list; point at the diagram and call out the WIS2.0 subscriber and the four-store data layer as the load-bearing pieces.

---

## Slide 14: Feasibility, Use Cases, and Demo

**Key points**
- Feasible today: the MVP (Open-Meteo tool-calling + LLM + SACHET CAP poller + React Native/PWA client) needs no gated credentials.
- Use cases to demo: farmer spray advisory (Marathi), fisherman sea-safety (Malayalam), commuter "Kya aaj barish hogi?" (Hindi), and a proactive cyclone alert to a coastal district.
- Live demo plan: one conversational query (voice, non-English) end-to-end, then trigger a CAP alert and show the geo-targeted push with the colour-coded severity card.
- Fallback for the demo: pre-recorded/cached path in case of venue network limits (offline cache is a real feature, not a hack).

**Speaker notes**
Show, do not tell. Run one voice query in a non-English language to prove ASR -> translate -> tool-call -> cited answer -> TTS, then fire a CAP alert (a captured/replayed SACHET sample is fine) and show it geo-matching and pushing with the right IMD colour band. Tie each demo moment to a use case from research_overview.md section 6. Have the offline cache path ready as a backup - and pitch that backup as a feature, because rural low-bandwidth resilience is exactly what the problem statement wants.

---

## Slide 15: Scalability, Risks, and Roadmap

**Key points**
- Scalability: microservices on Kubernetes with auto-scaling for cyclone/flood demand spikes; Redis hot-cache for sub-3-to-5-second answers; WebSocket + precomputed alert payloads.
- Key risks and mitigations: IMD allow-list delay -> ship on WIS2.0 + SACHET now; a single broker outage -> subscribe to multiple Global Brokers + SACHET RSS fallback; LLM hallucination -> tool-calling + citations + verbatim CAP; rural connectivity -> offline cache + SMS/cell-broadcast echo.
- Build sequence: (1) MVP on open sources, (2) add WIS2.0 real-time push, (3) add multilingual + voice, (4) add GFS/ECMWF NWP + historical RAG + agri/marine tools, (5) harden for production and register for gated sources.

**Speaker notes**
Cover scalability and architecture (evaluation parameter 5.7) and real-time performance (5.3) with the caching and auto-scaling story. Then show the risk table from architecture_and_innovation.md section 7 - naming risks and their mitigations signals maturity. Close this slide on the five-step build sequence so judges see a credible path from a hackathon MVP to a production system, with gated-source registration as a later authority upgrade rather than a blocker.

---

## Slide 16: Impact, Ask, and Closing

**Key points**
- Evaluation alignment: covers all eight features and scores across accuracy, multilingual/voice, latency, data breadth, UX/accessibility, innovation, scalability, and social impact.
- Social impact: serves farmers, fishermen, and rural and coastal communities in their own language, by voice, with life-saving geo-targeted alerts.
- Ask: support for IMD IP allow-listing / a data MoU, and access to MOSDAC / Bhuvan / Copernicus keys, to add authoritative depth on top of the already-working open build.
- Closing line: "World-class weather data, finally in a conversation, in your language, before the storm."

**Speaker notes**
Land the plane. Restate that WeatherGPT satisfies every evaluation parameter (map to research_overview.md section 5 and architecture_and_innovation.md section 8) and that its impact is measured in lives and livelihoods, not just features. Make the ask concrete and modest: we already work on open data; official access simply upgrades authority and depth. End on the one-line vision and thank the judges. Leave contact/repo details and a QR code on screen for the Q and A.

---

## Appendix slides (optional, for Q and A backup)

- **A1 - Captured CAP 1.2 sample:** the full Purulia thunderstorm CAP XML with the severity-to-IMD-colour mapping table (disaster_warning_systems.md sections 2 and 8).
- **A2 - WIS2.0 topic and broker details:** the `in-imd` topic string and the four public Global Brokers, plus the 201-dataset GDC probe result (international_apis_and_nwp.md section 9).
- **A3 - Full data-source access table:** open vs gated with observed HTTP statuses (architecture_and_innovation.md section 6; source detail in indian_data_sources.md and international_apis_and_nwp.md).
- **A4 - Feature-to-data-source mapping:** the eight features against their primary and fallback sources (architecture_and_innovation.md section 3).
- **A5 - Verified open-source components:** the GitHub tooling list with star counts (existing_projects_and_tech.md Part 1).
- **A6 - LLM / voice / translation options:** Bhashini vs AI4Bharat vs Whisper vs Llama vs Gemini, with pros and cons (existing_projects_and_tech.md Part 2).

---

*This outline synthesises the six WeatherGPT research files into a presentation-ready narrative. It introduces no new claims: every data source, HTTP status, CAP detail, tooling reference, and architectural decision cited here is documented in the linked files.*
