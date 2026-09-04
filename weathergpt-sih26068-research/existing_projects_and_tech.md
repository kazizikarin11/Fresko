# Existing Open-Source Projects and Enabling Technologies

Research file for SIH26068 "WeatherGPT". Part 1 is a table of **real** GitHub projects that can be reused when building WeatherGPT (weather chatbots and LLM agents, GRIB/NetCDF and NWP tooling, Open-Meteo clients, CAP alert parsers, and IMD-related tools). Part 2 covers the LLM, translation, and voice technology options for the multilingual (Feature 2) and voice (Feature 5) requirements: Bhashini, AI4Bharat IndicTrans2 / Indic-TTS / IndicWhisper, OpenAI Whisper, Meta Llama, and Google Gemini.

Every GitHub URL below was verified to resolve. Verification method: `curl -s -o /dev/null -w '%{http_code}' -L https://github.com/<owner>/<repo>` returned HTTP 200, and star counts and language were read live from the GitHub REST API (`https://api.github.com/repos/<owner>/<repo>`) on the research date. No repositories were invented; two candidates that returned HTTP 404 (`m0cef/open-meteo-py`, `vakyansh/vakyansh-models`) were dropped and replaced with verified equivalents. Star counts are point-in-time and will drift.

> Companion files: [research_overview.md](./research_overview.md), [indian_data_sources.md](./indian_data_sources.md), [international_apis_and_nwp.md](./international_apis_and_nwp.md), [disaster_warning_systems.md](./disaster_warning_systems.md).

---

## Part 1: Relevant GitHub projects (all URLs verified HTTP 200)

| Project | URL | Stars | Language | Relevance to WeatherGPT |
|---------|-----|-------|----------|-------------------------|
| **Open-Meteo** (server) | https://github.com/open-meteo/open-meteo | 6107 | Swift | The free weather API used as WeatherGPT's default/fallback data source. Self-hostable to remove rate limits. See international_apis_and_nwp.md. |
| **Open-Meteo Python client** | https://github.com/Open-Meteo/python-requests | 52 | Python | Official typed Python client for the Open-Meteo API. Direct data-layer dependency for the forecast/history features. |
| **Herbie** | https://github.com/blaylockbk/Herbie | 785 | Python | Downloads NWP model output (GFS, HRRR, IFS, etc.) from NOMADS/AWS/Google with `.idx` byte-range subsetting. Backbone for ingesting raw GFS/ECMWF into WeatherGPT. |
| **cfgrib** (ECMWF) | https://github.com/ecmwf/cfgrib | 460 | Python | Maps GRIB files to the NetCDF/xarray data model. Essential for decoding GFS/IFS GRIB2 into arrays for point extraction. |
| **ecmwf-opendata** | https://github.com/ecmwf/ecmwf-opendata | 337 | Python | Official downloader for ECMWF open (IFS/AIFS) forecast data. Feeds the medium-range horizon (Feature 4). |
| **eccodes-python** (ECMWF) | https://github.com/ecmwf/eccodes-python | 137 | Python | Python bindings to ecCodes for GRIB/BUFR decode; the low-level library behind cfgrib and WIS2box. |
| **xarray** | https://github.com/pydata/xarray | 4192 | Python | N-dimensional labelled arrays; the standard way to slice NetCDF/GRIB weather grids to a lat/lon point. Core data-processing dependency. |
| **SciTools/iris** | https://github.com/SciTools/iris | 723 | Python | Met Office library for analysing/manipulating CF-compliant weather and climate data cubes. Alternative/complement to xarray for climate analytics (Feature 6). |
| **NWS-CAP-parser** | https://github.com/morrissimo/NWS-CAP-parser | 31 | Python | Simple Python class to parse Common Alerting Protocol (CAP) XML. Reusable reference for the SACHET CAP parser (Feature 3/7). See disaster_warning_systems.md. |
| **cap2geojson** (WMO) | https://github.com/World-Meteorological-Organization/cap2geojson | 1 | Python | Official WMO tool to convert CAP XML into GeoJSON. Directly useful for turning SACHET CAP polygons into map-ready geo-matching input. |
| **disaster-warning-system-scripts** | https://github.com/patmull/disaster-warning-system-scripts | 9 | Python | CAP XML parsing plus HTML parsing and alert-insertion pipeline. Reference for an end-to-end CAP ingestion workflow. |
| **M.I.L.E.S** | https://github.com/small-cactus/M.I.L.E.S | 232 | Python | GPT-4 voice assistant with self-adapting prompts. Reference architecture for a voice-first LLM assistant (Feature 5). |
| **imd-ai-hub** | https://github.com/Iamutkarshkumar/imd-ai-hub | 1 | Python | Real-time AI weather dashboard for India (cities, states, multi-tier). Example of building an India-specific weather app around IMD data. |
| **langchain** | https://github.com/langchain-ai/langchain | 145357 | Python | LLM application framework: agents, tool-calling, and RAG orchestration. Candidate framework for WeatherGPT's query engine (tool-calling to weather APIs + RAG grounding). |
| **ollama** | https://github.com/ollama/ollama | 179831 | Go | Run open LLMs (Llama, Gemma, etc.) locally/on-prem. Enables private, cost-controlled model hosting for the query engine. |
| **llama.cpp** | https://github.com/ggml-org/llama.cpp | 126519 | C++ | Efficient CPU/GPU inference of LLaMA-family models; underpins quantised on-device/edge inference for low-resource deployment. |

### AI4Bharat and Indic-language repositories (Part 2 companions, URLs verified)

| Project | URL | Stars | Language | Relevance |
|---------|-----|-------|----------|-----------|
| **IndicTrans2** (AI4Bharat) | https://github.com/AI4Bharat/IndicTrans2 | 466 | Python | Open translation models for all 22 scheduled Indian languages. Core of the multilingual layer (Feature 2). |
| **IndicTransToolkit** | https://github.com/VarunGumma/IndicTransToolkit | 40 | Cython | Preprocessing/inference toolkit and PyPI package for IndicTrans2. Eases integration. |
| **Indic-TTS** (AI4Bharat) | https://github.com/AI4Bharat/Indic-TTS | 396 | Jupyter Notebook | Text-to-speech for Indian languages. Powers voice output (Feature 5). |
| **vistaar** (AI4Bharat) | https://github.com/AI4Bharat/vistaar | 90 | Python | Datasets/recipes for Indic ASR; the IndicWhisper speech-recognition work is released here. Powers voice input (Feature 5). |
| **IndicLLMSuite** (AI4Bharat) | https://github.com/AI4Bharat/IndicLLMSuite | 414 | Python | Blueprint + datasets for pretraining/fine-tuning Indic LLMs. Reference if fine-tuning a domain LLM for Indian weather. |
| **indicnlp_catalog** (AI4Bharat) | https://github.com/AI4Bharat/indicnlp_catalog | 638 | (docs) | Catalogue of NLP resources for Indic languages; a map of available models/datasets. |
| **openai/whisper** | https://github.com/openai/whisper | 108208 | Python | General multilingual speech-to-text (ASR), includes Hindi and other Indian languages. Baseline/fallback for voice input. |
| **meta-llama/llama-models** | https://github.com/meta-llama/llama-models | 7685 | Python | Official Meta Llama model utilities/licences. Reference for the open-weight LLM option. |

---

## Part 2: LLM, translation, and voice technology options

WeatherGPT needs three capabilities beyond weather data: (a) a **reasoning LLM** for natural-language understanding and generation grounded in weather data, (b) **translation** across Indian languages, and (c) **voice** (ASR for input, TTS for output). Below are the realistic options with pros and cons for the Indian-language and rural-accessibility requirements.

### 2.1 Bhashini (national language stack)

- **What it is:** the Government of India's National Language Translation Mission platform. Site verified live: `https://bhashini.gov.in/` (HTTP 200); developer dashboard `https://dashboard.bhashini.co.in/` (HTTP 200). Exposes **ULCA** APIs for ASR, translation (NMT), and TTS across Indian languages via a pipeline/inference API.
- **Models under the hood:** aggregates models contributed by Indian institutions, including AI4Bharat's IndicTrans2 (translation), IndicWhisper/Conformer ASR, and Indic-TTS voices.
- **License / cost:** government platform; free tiers for ASR/MT/TTS via registered API keys, intended for public-good applications like WeatherGPT.
- **Integration approach:** call the Bhashini pipeline API to (1) transcribe a spoken query (ASR), (2) translate the user's language to English for the LLM, (3) translate the LLM's English answer back, and (4) synthesise speech (TTS). One managed API covers Features 2 and 5.
- **Pros:** official, India-wide language coverage, no need to self-host models, aligned with a government problem statement, single API for ASR+MT+TTS.
- **Cons:** external dependency and network reliance (a problem for offline/rural use); latency and quota limits; less control than self-hosting; API maturity/stability varies.

### 2.2 AI4Bharat (IndicTrans2, IndicWhisper, Indic-TTS)

- **What it is:** open models from AI4Bharat (IIT Madras). Site verified live: `https://ai4bharat.iitm.ac.in/` (HTTP 200).
  - **IndicTrans2** - translation across all 22 scheduled Indian languages (repo verified, 466 stars).
  - **IndicWhisper** - Whisper fine-tuned for Indian-language ASR (released via the `vistaar` repo, verified, 90 stars).
  - **Indic-TTS** - text-to-speech voices for Indian languages (repo verified, 396 stars).
- **License / cost:** open-source (permissive/research-friendly; check per-repo, generally MIT/Apache-style for code and open model weights). Free to self-host.
- **Integration approach:** self-host IndicTrans2 + IndicWhisper + Indic-TTS behind an internal microservice (or pull them through Bhashini). Gives full control, on-prem privacy, and the option to run quantised models closer to the edge.
- **Pros:** purpose-built and best-in-class for Indian languages, open weights, self-hostable (no per-call cost, works in a controlled/offline-ish deployment), strong dialect coverage.
- **Cons:** you own the ops (GPU serving, scaling, updates); model sizes need real hardware; more engineering than calling Bhashini.

### 2.3 OpenAI Whisper (speech-to-text)

- **What it is:** open multilingual ASR model (repo verified, 108208 stars). Supports Hindi and several Indian languages out of the box; `whisper.cpp` enables efficient/edge inference.
- **License / cost:** MIT license; free to self-host. OpenAI also offers a hosted transcription API (paid).
- **Integration approach:** fallback/complement to IndicWhisper for voice input, especially for code-mixed or less-covered languages. Run self-hosted (whisper/faster-whisper) for cost control.
- **Pros:** robust, widely supported, easy to run, good baseline accuracy.
- **Cons:** accuracy on low-resource Indian languages and heavy dialects trails IndicWhisper; larger models need GPU for real-time.

### 2.4 Meta Llama (open-weight reasoning LLM)

- **What it is:** Meta's open-weight LLM family (Llama 3.x / 4). Official utilities repo verified (`meta-llama/llama-models`, 7685 stars); served locally via `ollama` (179831 stars) or `llama.cpp` (126519 stars).
- **License / cost:** Llama Community License (free below a large monthly-active-user threshold; some use restrictions). No per-token cost when self-hosted; you pay for compute.
- **Integration approach:** host Llama on-prem/GPU for the query engine, with LangChain-style tool-calling to weather APIs and RAG grounding on IMD/Open-Meteo/CAP data. Quantise via llama.cpp for cheaper inference; smaller variants can approach edge deployment.
- **Pros:** data stays in country/on-prem (privacy, compliance), no per-call cost, customisable/fine-tunable (e.g. with IndicLLMSuite) for weather + Indian-language domains, avoids vendor lock-in.
- **Cons:** requires GPU infrastructure and MLOps; raw multilingual Indian-language quality is weaker than dedicated Indic models, so pair it with IndicTrans2/Bhashini rather than relying on it for translation.

### 2.5 Google Gemini (hosted frontier LLM)

- **What it is:** Google's hosted multimodal LLM family (Gemini 1.5/2.x Flash and Pro), accessed via the Gemini API / Vertex AI. Strong native multilingual ability including Indian languages, large context windows, and multimodal (text/image/audio) input.
- **License / cost:** proprietary, hosted; usage-based pricing with a free tier for prototyping. No self-hosting.
- **Integration approach:** use as the reasoning LLM via API with function-calling to weather tools and RAG; can also handle some translation and audio understanding directly, reducing pipeline components for a prototype.
- **Pros:** fastest path to a strong multilingual, multimodal prototype; low ops burden; good Indian-language coverage; generous free tier for a hackathon.
- **Cons:** proprietary and cloud-only (data leaves the country, cost at scale, dependency on a vendor), less control, potential compliance concerns for government deployment.

### 2.6 Recommended composition for WeatherGPT

- **Voice in:** IndicWhisper (AI4Bharat) with OpenAI Whisper as fallback, or Bhashini ASR for a managed option.
- **Translation:** IndicTrans2 (self-hosted) or Bhashini NMT, keeping official CAP alert wording verbatim for life-safety messages.
- **Reasoning LLM:** a hosted model (Gemini) for the hackathon prototype for speed, with a self-hosted Llama path documented for a production, in-country, cost-controlled deployment.
- **Voice out:** Indic-TTS (AI4Bharat) or Bhashini TTS.
- **Orchestration:** LangChain-style tool-calling + RAG (grounding on Open-Meteo/IMD/CAP), with the CAP alert pipeline from `disaster_warning_systems.md` feeding proactive notifications.
- **Rationale:** this mix satisfies Feature 2 (multilingual) and Feature 5 (voice) with India-first open models, keeps a government-friendly self-hosting option (Bhashini + AI4Bharat + Llama), and still allows a fast hosted prototype (Gemini). It avoids single-vendor lock-in by treating the LLM as a swappable component behind the orchestration layer.
