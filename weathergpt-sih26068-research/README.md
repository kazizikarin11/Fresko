# WeatherGPT — SIH26068 Research

Research documentation for **Smart India Hackathon 2026** problem statement **SIH26068**:
*WeatherGPT — Conversational AI for Weather Forecasting, Alerts, and Climate Information*
(Ministry of Earth Sciences / India Meteorological Department).

Every website and API referenced here was **probed live** during research; observed HTTP
status codes and response samples are recorded in the files so nothing is assumed.

## Files

| File | Contents |
|------|----------|
| [research_overview.md](./research_overview.md) | Problem statement analysis, the 8 key features, suggested tech stack, evaluation parameters, use cases, and the master index + data-source matrix. |
| [indian_data_sources.md](./indian_data_sources.md) | Indian sources: IMD, IITM Pune, INCOIS, MOSDAC (ISRO/SAC), ISRO Bhuvan, NCMRWF, data.gov.in — access status, auth models, formats, integration notes. |
| [international_apis_and_nwp.md](./international_apis_and_nwp.md) | International APIs & NWP: Open-Meteo, OpenWeatherMap, WeatherAPI, Tomorrow.io, Visual Crossing, NOAA/NWS, GFS, ECMWF, Copernicus/ERA5, NASA POWER, and the WMO **WIS2.0 / MQTT** finding. |
| [disaster_warning_systems.md](./disaster_warning_systems.md) | NDMA/SACHET CAP feed (with a real captured CAP 1.2 alert), INCOIS tsunami, RSMC New Delhi cyclone, CWC floods, NRSC/Bhuvan, and the full CAP protocol + ingest pipeline. |
| [existing_projects_and_tech.md](./existing_projects_and_tech.md) | Verified GitHub projects (Open-Meteo, Herbie, cfgrib, xarray, langchain, ollama, AI4Bharat, etc.) plus the LLM / translation / voice options (Bhashini, AI4Bharat, Whisper, Llama, Gemini). |
| [architecture_and_innovation.md](./architecture_and_innovation.md) | Proposed end-to-end architecture, feature → data-source mapping, innovation & differentiators, risk table, and recommended build sequence. |
| [presentation_outline.md](./presentation_outline.md) | Slide-by-slide SIH pitch-deck outline (16 core slides + 6 Q&A appendix slides) with key points and speaker notes, synthesizing all the research above. |
| [weathergpt_ppt_content.md](./weathergpt_ppt_content.md) | Dense, per-slide content for the 6-page SIH-finalist-style deck (title, problem/solution/architecture, technical approach, feasibility & viability, impact & benefits, research & references). |
| **[weathergpt_presentation.pptx](./weathergpt_presentation.pptx)** | The actual PowerPoint file — 6 dense SIH-style slides with architecture diagrams, flowcharts, comparison tables, and a blue/green/white theme. Download and edit directly. |
| [generate_pptx.py](./generate_pptx.py) | The python-pptx generator script that produces `weathergpt_presentation.pptx` from the content above (re-run `python3 generate_pptx.py` after edits). |

## Key takeaways

1. **IMD's direct web APIs are IP-allow-listed (HTTP 401)** — but IMD publishes **201 datasets, including official CAP alerts**, onto the WMO **WIS2.0** network, reachable via **public MQTT brokers with anonymous credentials**. This bypasses the access barrier and matches the required MQTT/WIS2.0 stack.
2. **SACHET's CAP feed is live and open** (a real CAP 1.2 alert was captured), aggregating IMD + INCOIS + CWC + SDMA warnings into one stream.
3. The full system can be built today entirely on **confirmed-open sources**: WIS2.0 + SACHET + Open-Meteo + GFS + data.gov.in + NASA POWER.
