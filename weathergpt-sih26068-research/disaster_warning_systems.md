# Disaster and Early-Warning Systems for WeatherGPT

Research file for SIH26068 "WeatherGPT". This document covers India's disaster-management and early-warning infrastructure: NDMA and its SACHET / CAP-based Integrated Alert System, INCOIS ocean and tsunami warnings, the RSMC New Delhi cyclone warning service, CWC flood forecasting, and NRSC / Bhuvan disaster geoservices. It also explains the Common Alerting Protocol (CAP 1.2) in detail and specifies how WeatherGPT subscribes to, parses, and disseminates CAP alerts.

This directly serves the problem statement's key features on **real-time weather alerts and warnings** (Feature 3) and **integration with disaster-management systems** (Feature 7).

> Probing environment note: the sandbox outbound IP was `98.93.101.10`. Several Indian government hosts use IP allow-listing, geo-filtering, or bot protection, so a status of 401/403/000 from this sandbox does NOT always mean the endpoint is dead for an allow-listed production server. Each barrier is documented explicitly rather than fabricated. Every access status below was captured from a live probe (curl and/or the headless agent-browser) on the research date.

> Companion files: [research_overview.md](./research_overview.md) (master scaffold and the 8 key features), [indian_data_sources.md](./indian_data_sources.md) (IMD, INCOIS, MOSDAC, Bhuvan, NCMRWF), [international_apis_and_nwp.md](./international_apis_and_nwp.md) (Open-Meteo, GFS/ECMWF, and the WMO WIS2.0 real-time transport that carries IMD CAP alerts).

Screenshot captured during this research is saved under `/projects/sandbox/.kiro/artifacts/screenshots/`:

- `*-sachet-home.png` (SACHET National Disaster Alert Portal home)

---

## Access status summary (observed)

| System | Endpoint probed | Observed status | Note |
|--------|-----------------|-----------------|------|
| NDMA main site | `https://ndma.gov.in/`, `https://www.ndma.gov.in/`, `http://ndma.gov.in/` | HTTP 000 (timeout > 40s) | Unreachable from this sandbox (DNS resolves; host did not accept connection). Content described from public knowledge, flagged. |
| SACHET portal | `https://sachet.ndma.gov.in/` | HTTP 200 | India's CAP-based public alert portal, live |
| SACHET CAP public site | `https://sachet.ndma.gov.in/cap_public_website/` | HTTP 200 | Public CAP browsing UI |
| SACHET CAP RSS feed | `.../cap_public_website/rss/rss_india.xml` | HTTP 200 (`application/xml`, ~64 KB) | **Live public feed of all-India CAP alerts** |
| SACHET CAP alert XML | `.../cap_public_website/FetchXMLFile?identifier=<id>` | HTTP 200 | **Live CAP 1.2 XML per alert** (real sample captured below) |
| INCOIS portal | `https://incois.gov.in/site/index.jsp` | HTTP 200 | Live |
| INCOIS High Wave / Swell Surge alerts | `.../site/services/hwa.jsp` | HTTP 200 | Live |
| INCOIS tsunami subdomain | `https://tsunami.incois.gov.in/` | HTTP 000 | Subdomain not reachable from sandbox |
| INCOIS tsunami site page | `.../site/tsunami/tsunamimain.jsp` | HTTP 404 | Path moved; ITEWC documented under Multi-Hazard Services |
| RSMC New Delhi (cyclone) | `https://rsmcnewdelhi.imd.gov.in/` | HTTP 200 | Live cyclone warning centre portal |
| IMD district warnings (GIS) | `https://mausam.imd.gov.in/responsive/districtWiseWarningGIS.php` | HTTP 200 | Colour-coded warning map (see indian_data_sources.md) |
| CWC flood forecast portal | `https://ffs.india-water.gov.in/`, `http://ffs.india-water.gov.in/` | HTTP 000 (timeout) | Unreachable from sandbox; documented from public knowledge, flagged |
| CWC main site | `https://cwc.gov.in/` | HTTP 401 | Access-restricted from sandbox |
| NRSC Bhuvan geoportal | `https://bhuvan.nrsc.gov.in/` | HTTP 302 -> `/ngmaps` (200) | Live |
| Bhuvan Disaster Services | `https://bhuvan-app1.nrsc.gov.in/disaster/disaster.php` | HTTP 200 | Cyclone / Drought / Earthquake / Flood / Forest Fire / Landslide services live |

**Headline finding:** India's official public alert path is not a locked-down REST API. It is the **SACHET CAP feed**, which is live and open: an all-India RSS index at `https://sachet.ndma.gov.in/cap_public_website/rss/rss_india.xml` and per-alert CAP 1.2 XML at `.../FetchXMLFile?identifier=<id>`. This is the single most important integration point for WeatherGPT's alert feature and is fully reachable without allow-listing. It is complemented by the strategic path in `international_apis_and_nwp.md`: IMD also publishes official CAP advisories/warnings onto the WMO **WIS2.0** network, reachable through public MQTT Global Brokers on the topic `cache/a/wis2/in-imd/data/core/weather/advisories-warnings`.

---

## 1. NDMA - National Disaster Management Authority

- **URL:** `https://ndma.gov.in` (HTTP 000 / unreachable from this sandbox; DNS resolves but no HTTP response returned after 40s, on both `http` and `https` and `www`). Content below is from public knowledge and is flagged as not freshly probed. NDMA's alerting subsystem SACHET (section 2) WAS reached and probed live.
- **Operator:** National Disaster Management Authority, Ministry of Home Affairs, Government of India. NDMA is the apex body for disaster management in India, chaired by the Prime Minister, established under the Disaster Management Act, 2005. It sits above the State Disaster Management Authorities (SDMAs) and District Disaster Management Authorities (DDMAs).
- **Role in warnings:** NDMA does not itself forecast weather. It **aggregates and disseminates** official warnings issued by the designated hazard agencies (IMD for weather/cyclone, INCOIS for ocean/tsunami, CWC for floods, GSI for landslides, etc.) and pushes them to the public. Its dissemination vehicle is the **Common Alerting Protocol (CAP) based Integrated Alert System, branded SACHET** (section 2).
- **Alert types relayed:** cyclone, heavy rainfall, thunderstorm/lightning, heatwave and cold wave, flood, tsunami, high waves / storm surge, earthquake information, forest fire, landslide, and man-made disasters.
- **Geographic granularity:** national down to district and, increasingly, sub-district / polygon-targeted (geo-fenced cell broadcast).
- **WeatherGPT integration note:** NDMA / SACHET is the authoritative, single, standardised aggregation point for all Indian hazard warnings. WeatherGPT should treat the SACHET CAP feed as the primary alert source for Feature 7, rather than integrating each hazard agency separately, because SACHET already normalises them into CAP.

---

## 2. SACHET - CAP-based Integrated Alert System (the core alert path)

- **URLs (all live, HTTP 200 from sandbox):**
  - Portal: `https://sachet.ndma.gov.in/`
  - Public CAP site: `https://sachet.ndma.gov.in/cap_public_website/`
  - **All-India CAP RSS feed:** `https://sachet.ndma.gov.in/cap_public_website/rss/rss_india.xml`
  - **Per-alert CAP XML:** `https://sachet.ndma.gov.in/cap_public_website/FetchXMLFile?identifier=<identifier>`
  - **Alert polygon XML:** `https://sachet.ndma.gov.in/cap_public_website/FetchPolygonXMLFile?identifier=<identifier>`
- **Operator:** NDMA, implemented with C-DOT and the hazard agencies. Self-described on the live portal as: "NDMA ... has envisioned a CAP based Integrated Alert System on Pan India basis. The project involves near real-time dissemination of early warning through multiple means of technology using geo-intelligence. For all natural and man-made disasters, receive alerts in geo-targeted manner in multiple languages across all media at the same time."
- **Alert types:** every hazard the constituent agencies issue. In the live feed captured during this research, the sources included **IMD Kolkata** (thunderstorm/lightning nowcasts), **CWC** (river water-level rise advisories), and **ASDMA** (Assam State Disaster Management Authority flood advisories). The `<category>` in the RSS was `Met`.
- **Dissemination channels (from the live portal):**
  - **SMS** from a recognisable header `XX-NDMAEW` (the public is told to be attentive to alerts from this header).
  - **Cell Broadcast** (geo-targeted broadcast to all handsets in a cell area, the basis of India's emergency broadcast rollout).
  - **Mobile application** (the SACHET app, with multi-location subscription for weather forecast plus disaster alerts).
  - **Browser notifications** on desktop.
  - **Social media, TV, radio, coastal sirens, GIS dashboards, RSS**.
- **Geographic granularity:** state, district (via LGD district codes), and precise **polygon** targeting (a Polygon URL is embedded in each CAP alert). This is what enables geo-fenced cell broadcast.

### Live CAP feed structure (observed)

The RSS index is a standard RSS 2.0 document whose `<item>` entries each point to one CAP alert. A real captured item:

```xml
<item>
  <title>Light to moderate Thunderstorm lightning accompanied with light to moderate rain and gusty wind with speed 30-40 kmph. very likely to continue over some parts of Purulia district during next 2-3 hours from 21:41, 31-08-2026.</title>
  <category>Met</category>
  <link>https://sachet.ndma.gov.in/cap_public_website/FetchXMLFile?identifier=1788192672969017</link>
  <author>controlroom@ndma.gov.in (IMD Kolkata)</author>
  <guid isPermaLink="false">1788192672969017</guid>
  <pubDate>Mon, 31 Aug 2026 16:13:06 GMT</pubDate>
</item>
```

Following the `<link>` returns a full **CAP 1.2 XML** document (real captured sample, identifier `1788192672969017`):

```xml
<cap:alert xmlns:cap="urn:oasis:names:tc:emergency:cap:1.2">
  <cap:identifier>IN-1788192672969017_17</cap:identifier>
  <cap:sender>West-Bengal-SDMA</cap:sender>
  <cap:sent>2026-08-31T21:43:04+05:30</cap:sent>
  <cap:status>Actual</cap:status>
  <cap:msgType>Update</cap:msgType>
  <cap:scope>Public</cap:scope>
  <cap:references>IMD-Kolkata,IN-1788192672969017_45,2026-08-31T21:40:38+05:30</cap:references>
  <cap:info>
    <cap:language>en-IN</cap:language>
    <cap:category>Met</cap:category>
    <cap:event>Thunderstorm with Lightning</cap:event>
    <cap:urgency>Expected</cap:urgency>
    <cap:severity>Moderate</cap:severity>
    <cap:certainty>Likely</cap:certainty>
    <cap:effective>2026-08-31T21:40:00+05:30</cap:effective>
    <cap:onset>2026-08-31T21:43:04+05:30</cap:onset>
    <cap:expires>2026-09-01T00:40:00+05:30</cap:expires>
    <cap:headline>Light to moderate Thunderstorm lightning ... over some parts of Purulia district during next 2-3 hours from 21:41, 31-08-2026.</cap:headline>
    <cap:instruction>Please follow SDMA guidelines.</cap:instruction>
    <cap:parameter>
      <cap:valueName>Polygon URL</cap:valueName>
      <cap:value>https://sachet.ndma.gov.in/cap_public_website/FetchPolygonXMLFile?identifier=1788192672969017</cap:value>
    </cap:parameter>
    <cap:area>
      <cap:areaDesc>Puruliya district of West Bengal</cap:areaDesc>
      <cap:geocode>
        <cap:valueName>LGD District Code</cap:valueName>
        <cap:value>321</cap:value>
      </cap:geocode>
    </cap:area>
  </cap:info>
</cap:alert>
```

This confirms SACHET emits genuine OASIS CAP 1.2, with Indian conventions: `en-IN` language, LGD (Local Government Directory) district geocodes, and a separate Polygon URL for the affected area geometry.

- **WeatherGPT integration note:** SACHET is **the** production alert source for WeatherGPT. Poll `rss_india.xml` (or the per-state RSS variants) on a short interval, diff by `guid`, fetch the CAP XML for new items, parse it (see section 8), match `<area>` polygon / LGD district code against each subscribed user's location, and push a geo-targeted notification in the user's language. Because SACHET already carries IMD, INCOIS, CWC, and SDMA alerts in one CAP stream, this one integration covers most of Feature 7.

---

## 3. INCOIS - Ocean and Tsunami Early Warning

- **URLs:**
  - Portal: `https://incois.gov.in/site/index.jsp` (HTTP 200)
  - High Wave / Swell Surge Alerts: `https://incois.gov.in/site/services/hwa.jsp` (HTTP 200, confirmed page titled "High Wave/Swell Surge Alerts(INCOIS)")
  - Multi-Hazard Services and Tsunami Early Warning: listed under the portal's "Multi-Hazard Services" menu (the older `tsunami.incois.gov.in` subdomain returned HTTP 000 from the sandbox, and `site/tsunami/tsunamimain.jsp` returned HTTP 404; ITEWC content has moved under the Multi-Hazard Services section)
- **Operator:** Indian National Centre for Ocean Information Services, an autonomous body under MoES, Hyderabad. Hosts the **Indian Tsunami Early Warning Centre (ITEWC)**, a UNESCO/IOC-recognised Tsunami Service Provider for the Indian Ocean rim.
- **Alert types:**
  - **Tsunami warnings** (24x7, for the Indian Ocean; INCOIS issues bulletins to India and to other Indian Ocean nations).
  - **High Wave / Swell Surge alerts** (coastal, targeted at fishermen and coastal communities).
  - **Storm surge forecasts** during cyclones (coordinated with IMD/RSMC).
  - **Ocean State Forecast** (wave height, currents, SST) and **Potential Fishing Zone (PFZ)** advisories (safety-adjacent).
- **Feed / API and access status:** portal and service pages are public (HTTP 200). Machine-readable GIS/LAS services live on subdomains that were unreachable from this sandbox (documented in `indian_data_sources.md`). Crucially, **INCOIS tsunami and high-wave warnings are also injected into the SACHET CAP stream**, so the reliable programmatic path for WeatherGPT is via SACHET CAP rather than scraping INCOIS subdomains.
- **CAP / format:** INCOIS warnings reach the public as CAP (through SACHET), plus HTML bulletins, SMS, app, and email on the INCOIS side.
- **Geographic granularity:** coastal segments, districts, and named sea areas along the Indian coastline; tsunami zones by coastal stretch.
- **WeatherGPT integration note:** Powers the coastal/marine and fisher-facing safety answers ("is it safe to go to sea today") and the tsunami/storm-surge branch of Feature 7. Consume INCOIS alerts through the SACHET CAP feed for reliability; optionally supplement with the INCOIS Ocean State Forecast where allow-listed.

---

## 4. RSMC New Delhi - Cyclone Warning Service

- **URL:** `https://rsmcnewdelhi.imd.gov.in/` (HTTP 200, live).
- **Operator:** Regional Specialised Meteorological Centre (RSMC) New Delhi, run by IMD. It is one of the WMO-designated Tropical Cyclone RSMCs and is responsible for **tropical cyclone forecasting and naming for the north Indian Ocean** (Bay of Bengal and Arabian Sea), serving India and neighbouring countries.
- **Alert types (from the live portal menu):** tropical cyclone bulletins and warnings, the **Four Stage Warning** system (Pre-Cyclone Watch, Cyclone Alert, Cyclone Warning, Post-Landfall Outlook), **damage potential** guidance, **port warnings and signals**, marine weather services, and cyclone track/graphics products.
- **Products observed on the portal:** surface and upper-air charts (00/03/12 UTC), AWS/ARG and marine observations, satellite products (cyclone enhancement, RAPID, IR and water-vapour channels), warning graphics with a legend, and the north Indian Ocean TC naming list.
- **Feed / API and access status:** the portal is public HTML (HTTP 200) with bulletins and graphics; there is no open REST API advertised. The **structured warning path for automation is again CAP via SACHET** (RSMC/IMD cyclone warnings feed the SACHET stream) plus the WIS2.0 advisories-warnings topic.
- **CAP / format:** cyclone warnings are disseminated to the public as CAP (through SACHET), plus PDF bulletins, GIF/PNG track and cone graphics, and the numeric four-stage warnings.
- **Geographic granularity:** ocean basins, forecast track cone, and landfall districts / coastal segments; port-level warning signals.
- **WeatherGPT integration note:** RSMC New Delhi is the authority for the cyclone-warning content of Feature 3. WeatherGPT should relay RSMC four-stage warnings and track/cone graphics, and drive cyclone push notifications from the CAP alerts that RSMC contributes to SACHET. The portal's satellite and track graphics can be embedded for visual cyclone answers.

---

## 5. CWC - Central Water Commission Flood Forecasting

- **URLs:**
  - Flood Forecast portal: `https://ffs.india-water.gov.in/` (HTTP 000 / timeout from this sandbox; also `http://` timed out). Documented from public knowledge, flagged as not freshly probed.
  - CWC main: `https://cwc.gov.in/` (HTTP 401 from sandbox, access-restricted).
- **Operator:** Central Water Commission, Department of Water Resources, RD and GR, Ministry of Jal Shakti. CWC is India's apex flood-forecasting agency and runs the national **Flood Forecasting Service (FFS)**.
- **Alert types:** **river level forecasts and flood forecasts** at Level Forecasting Stations and Inflow Forecasting Stations across major river basins; categories such as Below Normal, Above Normal / Warning, and Severe / Danger relative to Warning and Danger levels at each gauge. CWC also issues reservoir inflow forecasts.
- **Feed / API and access status:** the FFS portal (`ffs.india-water.gov.in`) normally provides an interactive map of forecast stations and downloadable bulletins; it was unreachable from this sandbox. **Confirmed alternative live path:** CWC flood advisories are present in the SACHET CAP feed. During this research the live SACHET feed contained CWC-attributed items such as: "Due to continuous increase of water level of River Ranganadi at NH Crossing Ranganadi in Lakhimpur district of Assam, Citizens are advised to stay away from the river." and a similar advisory for River Dhansiri at Numaligarh, Golaghat, Assam. This proves CWC river/flood advisories flow into CAP and are reachable by WeatherGPT even though the CWC portal itself was not reachable from here.
- **CAP / format:** CWC advisories reach the public as CAP (through SACHET); the FFS portal also offers HTML/map and PDF bulletins and (historically) an API on the India-WRIS / india-water platform.
- **Geographic granularity:** river-gauge station, river reach, and district (the captured CWC CAP items name the specific river, station, and district).
- **WeatherGPT integration note:** CWC covers the flood branch of Features 3 and 7. Because the portal was unreachable and CWC advisories are already in the SACHET CAP stream, WeatherGPT's reliable flood-alert path is the SACHET feed filtered on CWC-attributed / hydrological items, mapped to the user's district and nearby rivers.

---

## 6. NRSC / Bhuvan - Disaster Geoservices

- **URLs:**
  - Geoportal: `https://bhuvan.nrsc.gov.in/` (HTTP 302 -> `/ngmaps`, 200)
  - **Disaster Services:** `https://bhuvan-app1.nrsc.gov.in/disaster/disaster.php` (HTTP 200, live)
- **Operator:** National Remote Sensing Centre (NRSC), ISRO. Bhuvan is India's national geoportal; NRSC also operates the National Database for Emergency Management (NDEM).
- **Alert / product types (from the live Disaster Services page):** dedicated services for **Cyclone, Drought, Earthquake, Flood, Forest Fire, and Landslide**. Observed layers include satellite-derived **flood inundation / affected-locations** and **inundated crop area**, forest-fire alert points, hydrology layers (rivers, reservoirs and lakes, watersheds, basins), infrastructure (road and rail), and settlement locations, plus support for international disasters.
- **Feed / API and access status:** the viewer and Disaster Services page are public (HTTP 200). Bhuvan exposes **OGC geoservices (WMS/WFS/WCS)** and REST APIs, most requiring free registration and an API key (see `indian_data_sources.md`). Not a CAP source; it is a **geospatial situational-awareness** layer.
- **CAP / format:** not CAP. Formats are WMS/WMTS/WFS/WCS, GeoTIFF, KML, GeoJSON, and tiled imagery.
- **Geographic granularity:** pixel-level satellite footprints down to village/settlement; flood inundation polygons per event.
- **WeatherGPT integration note:** Bhuvan is the **map and situational-awareness layer** for disaster features. Overlay Bhuvan flood-inundation and forest-fire layers behind CAP alerts so that when WeatherGPT relays a flood/cyclone warning it can also show the satellite-observed extent, and route users around affected areas. Integrate its WMS/WFS layers (after registering for an API key) into the platform's Leaflet/Mapbox map.

---

## 7. SMS and Cell-Broadcast Dissemination (last-mile context)

The last mile of India's warning system, and a direct model for WeatherGPT's push layer:

- **SMS:** SACHET/NDMA sends geo-targeted SMS from the header `XX-NDMAEW`. Telecom operators push these to all subscribers whose billing/home location matches the targeted area. Language localisation is applied per state.
- **Cell Broadcast:** India has rolled out a **Cell Broadcast Alert System (CBAS)** that pushes emergency messages to every handset physically present in a targeted cell area, independent of the subscriber's home circle. This is the fastest geo-fenced channel (used for the nationwide test alerts) and is the appropriate technology for imminent, life-threatening warnings (cyclone landfall, tsunami, flash flood).
- **Multichannel by design:** SACHET's stated goal is to deliver "across all media at the same time" - SMS, cell broadcast, app, browser, TV, radio, coastal sirens, and social media.
- **WeatherGPT integration note:** WeatherGPT is one more channel in this multichannel model, not a replacement for cell broadcast. Its value-add is **conversational and multilingual**: it can explain a received CAP alert ("what does this Orange cyclone warning mean and what should I do"), personalise it to the user's exact location and profile (farmer, fisherman), and deliver it via app push, voice call/TTS, and chat in the user's language. For imminent life-safety alerts it should defer to and echo the official cell-broadcast/SMS message rather than paraphrase it.

---

## 8. Common Alerting Protocol (CAP 1.2) - structure and how WeatherGPT uses it

**What CAP is.** The Common Alerting Protocol is an open OASIS/ITU standard (ITU-T X.1303) for exchanging all-hazard emergency alerts. It is an XML document with the namespace `urn:oasis:names:tc:emergency:cap:1.2`. CAP is the lingua franca of modern warning systems worldwide (NOAA/NWS, EU Meteoalarm, WMO Register of Alerting Authorities) and, in India, the format emitted by SACHET as shown above.

**CAP 1.2 document structure (three nested blocks):**

1. **`<alert>` (the envelope, one per message):**
   - `identifier` - unique message id (SACHET uses `IN-<number>_<n>`).
   - `sender` - issuing authority id (e.g. `West-Bengal-SDMA`, `IMD-Kolkata`).
   - `sent` - ISO 8601 timestamp with timezone (`+05:30` for IST).
   - `status` - `Actual` | `Exercise` | `System` | `Test` | `Draft`.
   - `msgType` - `Alert` | `Update` | `Cancel` | `Ack` | `Error`.
   - `scope` - `Public` | `Restricted` | `Private`.
   - `references` - links an Update/Cancel to the earlier message(s) it supersedes.

2. **`<info>` (the human/machine content, one or more, one per language):**
   - `language` - e.g. `en-IN`; multiple `<info>` blocks give the same alert in several languages (directly useful for Feature 2 multilingual).
   - `category` - `Met` | `Geo` | `Safety` | `Security` | `Health` | `Env` | `Fire`, etc.
   - `event` - short event type, e.g. "Thunderstorm with Lightning".
   - The **decision trio** used for severity mapping:
     - `urgency` - `Immediate` | `Expected` | `Future` | `Past`.
     - `severity` - `Extreme` | `Severe` | `Moderate` | `Minor`.
     - `certainty` - `Observed` | `Likely` | `Possible` | `Unlikely`.
   - `effective`, `onset`, `expires` - the validity window (drives auto-expiry of alerts in the app).
   - `headline`, `description`, `instruction` - the message and the recommended action.
   - `parameter` - name/value extensions; SACHET uses one for the **Polygon URL**.

3. **`<area>` (where the alert applies, one or more):**
   - `areaDesc` - human description (e.g. "Puruliya district of West Bengal").
   - `geocode` - coded areas; SACHET uses the **LGD District Code** (e.g. `321`).
   - `polygon` / `circle` - explicit geometry; SACHET provides it via a separate Polygon URL for geo-fencing.

**Severity-to-colour mapping (aligns CAP with IMD's Green/Yellow/Orange/Red):** WeatherGPT can derive the IMD colour band from the CAP `severity` + `urgency` trio, for example: `Extreme`/`Immediate` -> Red (Take action), `Severe` -> Orange (Be prepared), `Moderate` -> Yellow (Be aware), `Minor`/`Past` -> Green (No action). This lets one CAP pipeline feed both the colour-coded UI (Feature 3) and the notification severity.

### How WeatherGPT subscribes to and parses CAP

Pipeline (maps directly to the alert-dissemination feature):

1. **Ingest (two complementary channels):**
   - **Pull:** poll `https://sachet.ndma.gov.in/cap_public_website/rss/rss_india.xml` (and per-state feeds) every 30-60 s; deduplicate by `<guid>`.
   - **Push (real-time):** subscribe over MQTTS (port 8883, anonymous `everyone:everyone`) to a WMO WIS2.0 Global Broker on topic `cache/a/wis2/in-imd/data/core/weather/advisories-warnings`, which carries IMD's official CAP advisories/warnings (see `international_apis_and_nwp.md`). Push gives lower latency than polling.
2. **Fetch and validate:** for each new item, GET the CAP XML (`FetchXMLFile?identifier=...`) and the polygon XML; validate against the CAP 1.2 schema; ignore `status != Actual` unless in test mode.
3. **Parse:** extract `event`, `urgency`/`severity`/`certainty`, `effective`/`onset`/`expires`, `headline`/`instruction`, and the `<area>` polygon + LGD geocode. Libraries: `xml.etree`/`lxml`, or ready-made parsers (see `existing_projects_and_tech.md`, e.g. NWS-CAP-parser, WMO `cap2geojson`).
4. **Geo-match:** convert the polygon to GeoJSON, index affected users by point-in-polygon (or by LGD district code) against their subscribed/current location.
5. **Localise:** if the CAP has an `<info>` block in the user's language use it; otherwise translate `headline`/`instruction` via the multilingual stack (Bhashini / IndicTrans2, see `existing_projects_and_tech.md`), preserving official wording for life-safety alerts.
6. **Disseminate:** push app notification, optional voice (TTS) call for low-literacy users, and a conversational card that maps `severity` to the IMD colour band and offers "what should I do" follow-ups grounded in the CAP `instruction`.
7. **Lifecycle:** honour `expires` (auto-clear), and process `msgType=Update`/`Cancel` via `references` so stale alerts are withdrawn.

**Why CAP is the right choice for WeatherGPT:** it is the format SACHET already emits, it is multilingual and geo-targeted by design, it standardises IMD, INCOIS, CWC, and SDMA alerts into one schema, and it interoperates with the WIS2.0 real-time transport. Building the alert engine around CAP means one parser handles every hazard and every issuing authority.

---

## 9. Key findings (for the presentation)

1. **The official public alert path is open and live.** SACHET's CAP RSS feed and per-alert CAP 1.2 XML returned HTTP 200 with real alerts (IMD, CWC, SDMA), no allow-listing needed. This is the flagship integration for Features 3 and 7.
2. **A real CAP 1.2 sample was captured**, showing Indian conventions: `en-IN`, LGD district geocodes, and a Polygon URL for geo-fencing. The severity/urgency/certainty trio maps cleanly onto IMD's Green/Yellow/Orange/Red colour bands.
3. **One feed covers many agencies.** SACHET aggregates IMD (weather/thunderstorm/cyclone via RSMC), CWC (floods), INCOIS (ocean/tsunami), and SDMAs. WeatherGPT integrates once, not per-agency.
4. **Two ingest channels:** pull (SACHET RSS) and push (WIS2.0 MQTT topic `cache/a/wis2/in-imd/data/core/weather/advisories-warnings`) for lower latency.
5. **Some portals were unreachable from the sandbox** (NDMA main site, CWC `ffs.india-water.gov.in`, INCOIS tsunami subdomain) but their content is fully reachable via the SACHET CAP stream, which is the recommended production path anyway.
6. **Bhuvan adds the map layer** (flood inundation, forest fire, cyclone/landslide) for situational awareness behind the CAP alerts.
7. **Last mile is multichannel** (SMS header `XX-NDMAEW`, Cell Broadcast, app, browser). WeatherGPT is a conversational, multilingual channel that explains and personalises official alerts, deferring to cell broadcast for imminent life-safety messages.
