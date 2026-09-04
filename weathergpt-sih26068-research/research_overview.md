# WeatherGPT Research Overview

## SIH 2026 Problem Statement: SIH26068

**Title:** WeatherGPT - Conversational AI for Weather Forecasting, Alerts, and Climate Information

| Field | Detail |
|-------|--------|
| **Problem Statement ID** | SIH26068 |
| **Category** | Software |
| **Theme** | Disaster Management |
| **Organization** | Ministry of Earth Sciences (MoES) / India Meteorological Department (IMD) |
| **Deadline** | 20 September 2026 |

> **Access Note:** The official problem statement page at `https://sih.gov.in/sih2026PS#ViewProblemStatement26068` returned HTTP 403 (Forbidden) when probed via both `web_fetch` and headless `agent-browser` on the date of this research. The page at `https://sih.gov.in/sih2026PS` also returned 403. The content below is reconstructed from the task-provided problem statement details and publicly known SIH26068 context.

---

## 1. Problem Statement Summary

The Ministry of Earth Sciences (MoES), through the India Meteorological Department (IMD), seeks a **Conversational AI platform** - branded "WeatherGPT" - that enables citizens, professionals, and government agencies to interact with weather forecasting, alert, and climate information through **natural language conversations** in **multiple Indian languages**.

India faces diverse weather-related challenges: tropical cyclones, monsoon floods, heatwaves, droughts, agricultural dependency on rainfall, and aviation weather hazards. Current weather information delivery relies on static bulletins, websites, and apps that require users to interpret technical meteorological data themselves. WeatherGPT aims to bridge this gap by providing an intelligent conversational interface that can:

- Translate complex meteorological data into plain-language, actionable insights
- Deliver location-specific, time-sensitive weather forecasts and severe weather alerts
- Support multilingual interaction (Hindi, English, and regional Indian languages)
- Serve diverse user groups from farmers to emergency responders
- Integrate real-time data from IMD and other national/international weather data sources

---

## 2. The 8 Key Features

The problem statement identifies eight core features that the WeatherGPT platform must deliver:

### Feature 1: Natural Language Weather Queries
Users must be able to ask weather-related questions in natural, conversational language (e.g., "Will it rain in Mumbai tomorrow?", "What is the temperature in Delhi right now?"). The system should understand intent, extract location and time parameters, and return accurate, contextual responses drawn from authoritative weather data sources.

### Feature 2: Multilingual Support
The platform must support **multiple Indian languages** including but not limited to Hindi, English, Tamil, Telugu, Bengali, Marathi, Gujarati, Kannada, Malayalam, Punjabi, and Odia. Users should be able to converse in their preferred language, and the system must respond in the same language with accurate weather terminology.

### Feature 3: Real-Time Weather Alerts and Warnings
The system must deliver **proactive, real-time severe weather alerts** - including cyclone warnings, heavy rainfall alerts, heatwave advisories, fog alerts, thunderstorm warnings, and flood bulletins - pushed to users based on their registered location or current geolocation. Alerts should follow IMD's color-coded warning system (Green, Yellow, Orange, Red).

### Feature 4: Location-Specific Forecasts
WeatherGPT must provide **hyper-local, location-specific weather forecasts** at district, city, and (where data permits) sub-district or block level. It should support forecasts at multiple time horizons: nowcast (0-3 hours), short-range (up to 3 days), medium-range (3-10 days), and extended range/seasonal outlooks.

### Feature 5: Voice-Based Interaction
The platform should support **voice input and voice output** to serve users with limited literacy or those who prefer spoken interaction. This includes speech-to-text (ASR) for query intake and text-to-speech (TTS) for response delivery, both supporting multiple Indian languages and dialects.

### Feature 6: Historical Weather Data and Climate Analytics
Users should be able to query **historical weather data and climate trends** - for example, "What was the average rainfall in Rajasthan last monsoon?" or "Show temperature trends for Chennai over the past 10 years." The system should support basic climate analytics, trend visualization, and comparisons across time periods and regions.

### Feature 7: Integration with Disaster Management Systems
WeatherGPT must integrate with India's **disaster management and early warning infrastructure**, including NDMA (National Disaster Management Authority), SDMA (State Disaster Management Authorities), INCOIS (Indian National Centre for Ocean Information Services) tsunami warnings, and CWC (Central Water Commission) flood forecasting. The platform should relay official warnings and advisories and serve as a conversational front-end for disaster preparedness information.

### Feature 8: Agriculture-Specific Weather Advisories
The system should generate **agriculture-focused weather advisories** - including crop-specific weather guidance, sowing/harvesting window recommendations based on forecast data, pest/disease risk alerts linked to weather conditions, and irrigation scheduling advice. This feature targets the farmer community, who form a primary user base for weather information in India.

---

## 3. Expected Solution Components

The problem statement expects a solution architecture comprising the following components:

### 3.1 Mobile Conversational Application
- Cross-platform mobile app (Android and iOS) serving as the primary user interface
- Chat-based UI with support for text and voice input/output
- Offline capability for basic cached forecasts and alerts in low-connectivity rural areas
- Lightweight design optimized for low-end smartphones prevalent in rural India
- Push notification system for proactive weather alerts

### 3.2 Backend Integration Layer
- APIs to connect with IMD real-time observation networks (AWS, ARG, radar, satellite)
- Integration with international NWP (Numerical Weather Prediction) model outputs (GFS, ECMWF, etc.)
- Connectors to disaster warning systems (NDMA, INCOIS, CWC)
- Data normalization and harmonization pipeline for multi-source weather data
- Caching and data freshness management for frequently queried parameters

### 3.3 LLM-Powered Query Engine
- Large Language Model (LLM) fine-tuned or prompted for meteorological domain knowledge
- Natural Language Understanding (NLU) for intent classification and entity extraction (location, time, weather parameter)
- Retrieval-Augmented Generation (RAG) to ground responses in authoritative, real-time weather data
- Multilingual NLU and NLG (Natural Language Generation) pipeline
- Guardrails to prevent hallucination of weather data and ensure responses are traceable to source data

### 3.4 Scalable Real-Time Data Ingestion
- Stream processing pipeline for real-time weather observations (temperature, rainfall, wind, humidity)
- Ingestion of radar and satellite imagery at regular intervals
- Processing of NWP model outputs (GRIB/NetCDF formats)
- Time-series database for efficient storage and retrieval of weather observations
- Event-driven alert pipeline that triggers notifications when thresholds are breached

---

## 4. Suggested Technology Stack

| Layer | Technologies |
|-------|-------------|
| **Frontend / Mobile** | React Native or Flutter (cross-platform), Progressive Web App (PWA) for web access |
| **Voice / ASR / TTS** | Google Speech-to-Text, Azure Cognitive Services, Bhashini (Indian language ASR/TTS from MeitY), Vakyansh, AI4Bharat Indic models |
| **LLM / NLU** | OpenAI GPT-4 / GPT-4o, Google Gemini, or open-source alternatives (LLaMA 3, Mistral); fine-tuned for meteorological domain; LangChain or LlamaIndex for orchestration |
| **RAG / Vector Store** | Pinecone, Weaviate, ChromaDB, or pgvector for embedding-based retrieval of weather context |
| **Backend** | Python (FastAPI / Django), Node.js; microservices architecture |
| **Data Ingestion** | Apache Kafka or AWS Kinesis for streaming; Apache Airflow for batch ETL; GRIB/NetCDF parsers (cfgrib, xarray, netCDF4) |
| **Database** | PostgreSQL + PostGIS (geospatial), TimescaleDB (time-series), Redis (caching), MongoDB (document store for unstructured data) |
| **Geospatial** | GDAL, Rasterio, Leaflet/Mapbox for map visualization |
| **Cloud / Infrastructure** | AWS, GCP, or Azure; Kubernetes for orchestration; auto-scaling for demand spikes during severe weather events |
| **Monitoring / Observability** | Prometheus, Grafana, ELK stack for log aggregation |
| **Translation / Localization** | Bhashini API, Google Translate API, IndicTrans2 (AI4Bharat open-source translation model) |

---

## 5. Evaluation Parameters

Solutions submitted for SIH26068 are expected to be evaluated on the following parameters:

### 5.1 Accuracy and Reliability
- Correctness of weather data presented to users (traceable to IMD/authoritative sources)
- Accuracy of NLU intent and entity extraction (location, time, weather parameter)
- Reduction in hallucinated or fabricated weather information
- Consistency of responses across repeated queries

### 5.2 Multilingual and Voice Capability
- Number of Indian languages supported with acceptable quality
- Quality of ASR (speech recognition accuracy) and TTS (naturalness, intelligibility)
- Handling of code-mixed queries (e.g., Hinglish)
- Dialect adaptability

### 5.3 Real-Time Performance and Latency
- Response time from query to answer (target: under 3-5 seconds)
- Alert delivery latency from IMD bulletin issuance to user notification
- System availability and uptime (target: 99.9%)
- Performance under load (concurrent users during severe weather events)

### 5.4 Data Integration Breadth
- Number and diversity of weather data sources integrated (IMD, international NWP, satellite, radar)
- Coverage of forecast horizons (nowcast through seasonal)
- Geospatial granularity (district-level, block-level)

### 5.5 User Experience and Accessibility
- Ease of use for non-technical users (farmers, elderly, low-literacy populations)
- Quality of conversational flow (context retention, follow-up questions)
- Accessibility compliance (screen readers, high contrast, large text)
- Offline or degraded-mode functionality

### 5.6 Innovation and Differentiation
- Novel approaches to weather data presentation (visualizations, interactive maps, personalized dashboards)
- Innovative use of AI/ML beyond basic LLM (e.g., hyperlocal forecast models, crop-weather correlation models)
- Integration depth with disaster management workflows
- Contribution to open-source community or public data ecosystem

### 5.7 Scalability and Architecture
- Ability to scale horizontally to millions of concurrent users
- Efficient handling of streaming data at scale
- Clean, modular, maintainable codebase
- Documentation quality and API design

### 5.8 Social Impact and Reach
- Potential to serve underserved populations (rural farmers, fishermen, tribal communities)
- Potential lives and livelihoods saved through timely alerts
- Alignment with government initiatives (Digital India, Aatmanirbhar Bharat, PM-KISAN)

---

## 6. Use Cases

### 6.1 Farmers and Agricultural Workers
- **Scenario:** A farmer in Maharashtra asks in Marathi: "Should I spray pesticide this week?" WeatherGPT checks the 3-day forecast, identifies expected rainfall, and advises postponing the spray to avoid washoff, saving input costs.
- **Value:** Reduced crop losses, optimized input usage, better harvest planning aligned with monsoon patterns.

### 6.2 Aviation and Transport
- **Scenario:** A pilot or airline dispatcher queries: "What are the visibility conditions at IGI Airport for the next 6 hours?" WeatherGPT retrieves fog/visibility nowcast data, METAR/TAF reports, and presents them in plain language.
- **Value:** Enhanced flight safety, reduced weather-related delays, better operational planning.

### 6.3 Flood and Cyclone Early Warning
- **Scenario:** A district collector in Odisha receives a proactive alert: "Cyclone DANA is expected to make landfall near Puri in 48 hours with wind speeds of 120 km/h. Red alert issued. Evacuate low-lying areas." The collector asks follow-up questions about expected rainfall, storm surge height, and affected districts.
- **Value:** Faster evacuation decisions, reduced casualties, coordinated disaster response.

### 6.4 Smart City and Urban Planning
- **Scenario:** A municipal official in Bengaluru asks: "What is the urban heat island effect trend for our city over the past 5 years?" WeatherGPT retrieves historical temperature data, compares urban vs. surrounding rural temperatures, and provides climate analytics.
- **Value:** Data-driven urban planning, heat action plans, green infrastructure prioritization.

### 6.5 Climate Analytics and Research
- **Scenario:** A climate researcher queries: "Compare monsoon rainfall anomalies across Indian states for the last 20 years." WeatherGPT retrieves historical gridded rainfall data, computes anomalies, and presents trends with visualizations.
- **Value:** Accelerated climate research, accessible historical data, support for policy decisions.

### 6.6 General Public and Daily Use
- **Scenario:** A commuter in Delhi asks in Hindi: "Kya aaj barish hogi?" (Will it rain today?). WeatherGPT provides a simple, clear response with probability and expected timing.
- **Value:** Everyday convenience, travel planning, event scheduling based on reliable forecasts.

### 6.7 Fishermen and Coastal Communities
- **Scenario:** A fisherman in Kerala asks in Malayalam about sea conditions. WeatherGPT provides wave height, wind speed, and advisories on whether it is safe to venture out to sea.
- **Value:** Safety at sea, reduced drowning incidents, optimized fishing operations aligned with weather windows.

---

## 7. Research Map / Index

This research effort is organized across the following Markdown files. Each file covers a specific domain of the WeatherGPT research:

| # | File | Description |
|---|------|-------------|
| 1 | [research_overview.md](./research_overview.md) | *This file.* Master scaffold: problem statement analysis, key features, evaluation parameters, use cases, and index of all research files. |
| 2 | [indian_data_sources.md](./indian_data_sources.md) | Deep dive into Indian weather and climate data sources: IMD, ISRO/MOSDAC, INCOIS, CWC, IITM, Mausam portal, Open Government Data (OGD), and state-level sources. Documents APIs, data types, access mechanisms, formats, and integration notes. |
| 3 | [international_apis_and_nwp.md](./international_apis_and_nwp.md) | International weather APIs and Numerical Weather Prediction (NWP) models: Open-Meteo, OpenWeatherMap, ECMWF, GFS/NOAA, Copernicus CDS, NASA POWER, and others. Covers free vs. paid tiers, formats (GRIB, NetCDF, JSON), and how they complement Indian data. |
| 4 | [disaster_warning_systems.md](./disaster_warning_systems.md) | Disaster management and early warning systems: NDMA, SDMA, INCOIS tsunami alerts, CWC flood forecasting, CAP (Common Alerting Protocol) feeds, SACHET platform, and integration pathways for WeatherGPT. |
| 5 | [existing_projects_and_tech.md](./existing_projects_and_tech.md) | Survey of existing open-source projects, AI/ML tools, multilingual/voice technologies (Bhashini, AI4Bharat, IndicTrans2), weather chatbots, and enabling frameworks (LangChain, LlamaIndex) relevant to WeatherGPT. |
| 6 | [architecture_and_innovation.md](./architecture_and_innovation.md) | Proposed WeatherGPT architecture, innovation summary, unique differentiators, and technical design decisions. Synthesizes all research into a cohesive system design and highlights areas of novelty for the SIH evaluation. |
| 7 | [presentation_outline.md](./presentation_outline.md) | Structured outline for the SIH presentation/pitch deck, mapping research findings to presentation slides with speaker notes and key talking points. |

---

## 8. Data Source Coverage Matrix (Skeleton)

This table will be populated progressively as data sources are researched in [indian_data_sources.md](./indian_data_sources.md) and [international_apis_and_nwp.md](./international_apis_and_nwp.md).

| Source | Type | Data Available | Access / API | Format | Cost | WeatherGPT Use |
|--------|------|---------------|-------------|--------|------|----------------|
| IMD Mausam Portal | Indian - Govt | Current weather, forecasts, warnings, radar, satellite imagery | Web portal; API endpoints observed (HTTP 401 without proper access) | HTML, Images, API (JSON - restricted) | Free (public portal) | Primary source for Indian weather observations and official forecasts |
| IMD AWS/ARG Network | Indian - Govt | Automatic weather station and rain gauge data (temp, humidity, wind, rainfall) | Requires institutional access or OGD | CSV, JSON | Free (govt) | Real-time surface observations for hyper-local forecasts |
| ISRO MOSDAC | Indian - Govt | Satellite imagery (INSAT-3D/3DR), derived products, NWP outputs | Web portal + API | HDF5, GeoTIFF, PNG | Free | Satellite-based weather monitoring, cloud/rainfall estimation |
| INCOIS | Indian - Govt | Ocean state forecast, tsunami warnings, PFZ (Potential Fishing Zone), sea surface temperature | Web portal + API | Various (NetCDF, images, text bulletins) | Free | Ocean/coastal weather, tsunami alerts, fisher advisories |
| CWC (Central Water Commission) | Indian - Govt | River water levels, flood forecasting, reservoir data | Web portal | HTML, PDF | Free | Flood warning integration, river level alerts |
| Open Government Data (OGD) | Indian - Govt | Historical weather datasets, climate normals, rainfall data | data.gov.in API | CSV, JSON, XML | Free | Historical queries, climate analytics |
| Open-Meteo | International - Free | Global weather forecasts, historical data, air quality, marine, climate projections | REST API (confirmed HTTP 200, no key needed) | JSON | Free (open-source) | Fallback/supplementary global forecast data, historical queries |
| OpenWeatherMap | International - Freemium | Current weather, forecasts, historical data, weather maps, alerts | REST API (key required) | JSON, XML | Free tier + paid plans | Supplementary current conditions and short-range forecasts |
| ECMWF / Copernicus CDS | International - Research | ERA5 reanalysis, seasonal forecasts, high-resolution NWP | CDS API (registration required) | GRIB, NetCDF | Free (research/education) | High-quality NWP data, reanalysis for climate analytics |
| NOAA GFS | International - Free | Global Forecast System model outputs (up to 16 days) | NOMADS / AWS Open Data | GRIB2 | Free | Medium-range global forecast data |
| NASA POWER | International - Free | Solar radiation, meteorological data for agriculture/energy | REST API | JSON, CSV, NetCDF | Free | Agri-weather analytics, solar radiation for crop models |
| Bhashini | Indian - Govt (MeitY) | ASR, TTS, Machine Translation for Indian languages | API (Bhashini platform) | JSON (audio in WAV/MP3) | Free (govt initiative) | Multilingual voice interaction pipeline |
| NDMA | Indian - Govt | Disaster alerts, guidelines, SACHET SMS alert system | Web portal + SACHET | HTML, SMS, CAP/XML | Free | Disaster alert relay, preparedness information |
| *Additional sources to be added during research* | | | | | | |

---

## 9. Key Observations and Research Priorities

### 9.1 Data Access Challenges
- **IMD API access** is restricted. The Mausam portal (mausam.imd.gov.in) is accessible (HTTP 200) but individual API endpoints like `current_wx_api.php` and `cityweather.php` return HTTP 401 without proper referrer or station-id parameters. This will need further investigation.
- **SIH official page** (sih.gov.in) returned HTTP 403 during this research. The problem statement details are reconstructed from task-provided context.
- Many Indian government data portals have inconsistent API availability and may require institutional credentials or special access arrangements.

### 9.2 Priority Research Areas
1. **Indian data sources** - Probe IMD, MOSDAC, INCOIS, CWC, and OGD portals to document exact API endpoints, access requirements, and data formats (FEAT-002)
2. **International APIs and NWP** - Validate Open-Meteo (confirmed working), evaluate OpenWeatherMap, ECMWF CDS, GFS, and other international sources (FEAT-003)
3. **Disaster warning systems** - Map NDMA, SACHET, CAP feeds, and integration pathways (FEAT-003)
4. **Existing projects and tech** - Survey open-source weather chatbots, multilingual AI tools (Bhashini, AI4Bharat), and relevant frameworks (FEAT-004)
5. **Architecture and innovation** - Synthesize all research into a proposed architecture with clear differentiators (FEAT-005)

### 9.3 Confirmed Findings from Initial Probes
- **Open-Meteo API**: `https://api.open-meteo.com/v1/forecast` returns HTTP 200, provides free JSON weather data, no API key needed. Confirmed working with latitude/longitude and current+daily parameters.
- **IMD Mausam Portal**: `https://mausam.imd.gov.in` returns HTTP 200 (site is up). API endpoints are access-restricted (HTTP 401).
- **Runtime environment**: Node.js v22.23.2, Python 3.9.25, agent-browser CLI available.

---

*This document serves as the central reference for the WeatherGPT SIH26068 research effort. Each linked file will be populated with detailed findings as the research progresses through subsequent features.*
