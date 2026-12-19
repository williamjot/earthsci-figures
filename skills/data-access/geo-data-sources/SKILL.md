---
name: geo-data-sources
description: Find, query and log solid-earth geoscience data - compiled geochemistry (GEOROC, EarthChem Portal, PetDB, GEOCHRON), stratigraphy and geological maps (Macrostrat, OneGeology, national geological surveys such as USGS, BGS, Geoscience Australia, GSC, BRGM, SGB-CPRM, GSJ, GSI), topography and bathymetry (ETOPO, GEBCO, Copernicus DEM), geophysics (World Stress Map, global heat-flow database, Slab2, CRUST1.0), plate models and earthquake catalogues. Read this before pulling external data into an analysis; it covers access setup, query logging, licences, dataset citation and screening of compiled data.
license: Apache-2.0
metadata:
  display-name: Geoscience data sources
  adapted-from: managed-model-endpoints (Claude Science bundled skill, Apache-2.0) - section layout; content replaced (data services instead of model services)
  verification: Macrostrat API v2 units endpoint queried on 2026-12-19 (valid response; no units returned for a South American test location). All other endpoints change over time - resolve links from provider landing pages at run time.
---

# Geoscience data sources

Most geoscience analyses start by pulling data someone else compiled. The rules
below keep that step reproducible and honest: the source, version, query and
filters are always recorded, links are never invented, and compiled data are
screened before they meet your own.

## Querying a source — first cells

1. Start from the provider's home page or a search, and record the exact landing
   page used. **Never invent a dataset URL or DOI.**
2. Log every query in `queries.csv`: database, date, filters (rock type, tectonic
   setting, region, age), number of records, file saved.
3. Keep the raw download untouched; write filtered data to a new file.

Macrostrat example (check parameters on the API documentation page first):

```python
import requests, pandas as pd
r = requests.get("https://macrostrat.org/api/v2/units", params={"lat": 44.5, "lng": -110.5, "response": "long"}, timeout=30)
units = pd.DataFrame(r.json()["success"]["data"])   # may be empty outside covered regions
```

## Access setup — once per machine

Some providers need an account or token (NASA Earthdata for polar data, some
national surveys, commercial imagery). The user creates accounts and enters
credentials themselves; store tokens in the provider's recommended place (e.g. a
`.netrc` the user writes), never in scripts or logs.

## Catalogue

| Domain | Source | Notes |
|---|---|---|
| Igneous & mantle geochemistry | GEOROC (DIGIS, Göttingen) | Precompiled files by setting; check version date |
| Ocean-floor & general geochemistry | EarthChem Portal, PetDB | Portal search with export |
| Geochronology | GEOCHRON (EarthChem), regional compilations | Many ages exist only in papers |
| Stratigraphy & map units | Macrostrat (API v2) | Dense coverage in North America, sparse elsewhere: fall back to national surveys |
| Geological maps across borders | OneGeology portal | Map services from many national surveys |
| National geological surveys | USGS (USA), BGS (UK), Geoscience Australia, GSC (Canada), BRGM (France), BGR (Germany), SGB-CPRM (Brazil), SERNAGEOMIN (Chile), GSJ/AIST (Japan), GSI (India), and others | Maps, reports, aerogeophysics, geochemistry, boreholes; licences vary by country |
| Topography / bathymetry | ETOPO 2022 (NOAA NCEI), GEBCO grid, Copernicus DEM | PyGMT `load_earth_relief` wraps a GMT-hosted global relief product |
| Stress | World Stress Map (GFZ) | Filter by quality (A–C) and state it |
| Heat flow | Global Heat Flow Database (IHFC) | Use its quality flags |
| Slabs | Slab2 (USGS) | Depth, dip and thickness grids |
| Crust / lithosphere | CRUST1.0, LITHO1.0, regional receiver-function compilations | Low resolution: context only |
| Plate models | EarthByte models via plate-model-manager (`plate-reconstruction`) | Record model name and version |
| Earthquakes | USGS ComCat, ISC, Global CMT (`seismotectonics`) | Record provider and magnitude type |
| Polar and glacier data | see `ice-sheet-data` | |
| Repositories | PANGAEA, Zenodo, figshare, journal supplements | Search by the paper's DOI |

## Remote services — APIs and portals

APIs (Macrostrat, FDSN, OpenAlex-style catalogues) are preferable to scraping:
they return structured data and versioned responses. Portals without APIs are used
manually or through documented bulk downloads; do not automate around terms of use.

## Screening compiled data

Before compiled data enter an analysis: remove duplicates (one sample in several
papers), separate analytical methods, flag missing uncertainties, apply an
alteration screen (LOI threshold), harmonise units (ppm vs wt%), detect already
normalised values, and flag low-precision coordinates. Report how many records each
filter removed. Then analyse with `geochem-data-analysis`.

## Citation and licences

Cite each dataset with the provider's requested citation and version, and the
original data papers when the compilation asks for it (GEOROC and EarthChem do).
State the licence (CC-BY, CC-BY-NC, survey terms) that applies to anything you
redistribute.

## Failures

| You see | It means / do this |
|---|---|
| Empty result from an API | No coverage for the area (common for Macrostrat outside North America) or wrong parameters; check the docs and fall back to national surveys |
| HTTP 429 / throttling | Too many requests; slow down and batch |
| Columns shift between downloads | Provider changed the export format or version; record it and re-harmonise |
