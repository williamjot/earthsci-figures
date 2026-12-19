# Phase 3 — Petrology, geochemistry & geochronology

**When:** `waypoints/setting_stratigraphy.json` exists, `waypoints/petrology_geochronology.json` doesn't.

## Objective

Compile the rock record: what rocks and minerals, at what conditions, with what
chemical signature and at what time. Covers report Sections 3 and 4.

## Actions

**Step 1: Petrology**
- Main rock types per unit; diagnostic mineral assemblages and textures
- Metamorphic grade and facies; igneous series and differentiation trends
- P–T estimates and P–T paths: for each, method (conventional thermobarometry,
  pseudosection with named database, Zr-in-rutile, Ti-in-zircon…), value ± uncertainty,
  sample, reference

**Step 2: Geochemistry and isotopes**
- Whole-rock major and trace elements: classification and tectonic discrimination
  as reported (state which diagrams and their limitations)
- Isotopic systems (Sr–Nd–Pb–Hf–O): ranges and what they are taken to show
- Optional: query GEOROC/EarthChem through `geo-data-sources` for compiled data and
  report n, date of query and filters used. Do not mix compiled values with
  literature summaries without saying so

**Step 3: Geochronology**
- An age table: event, age ± 2σ, system and mineral (U–Pb zircon, monazite, titanite;
  Ar–Ar; Lu–Hf garnet; Re–Os…), method (ID-TIMS, LA-ICP-MS, SHRIMP), sample, reference
- What each age dates (crystallization, metamorphism, cooling, deposition-maximum)
- Thermochronology (apatite/zircon fission track, (U–Th)/He) and the cooling or exhumation history
- For glaciological targets: exposure dating, deglaciation chronology, sediment-core ages

**Step 4: Write `waypoints/petrology_geochronology.json`**
Follow `references/waypoint-schemas.md`, including the `age_table` and `pt_table` arrays.

## Guidance

- Never round, recalculate or convert an age or P–T value without saying so; keep
  the published uncertainty level (1σ vs 2σ) and say which it is
- Flag old ages from methods now considered unreliable for the question
  (e.g. whole-rock Rb–Sr or K–Ar for crystallization of metamorphosed rocks)
- Prefer the original data paper over a review that quotes it
