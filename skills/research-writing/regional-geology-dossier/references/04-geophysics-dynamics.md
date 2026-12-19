# Phase 4 — Geophysics & present-day dynamics

**When:** `waypoints/petrology_geochronology.json` exists, `waypoints/geophysics_dynamics.json` doesn't.

## Objective

Describe the deep structure and what the system is doing today. Covers report
Section 5. For a purely ancient, inactive unit this phase may be short — that
is correct, not a gap.

## Actions

**Step 1: Crust and lithosphere structure**
- Crustal thickness (receiver functions, refraction), lithosphere thickness,
  tomographic anomalies, gravity and magnetic signatures, heat flow
- Effective elastic thickness and flexure, where published

**Step 2: Activity (solid Earth)**
- Seismicity: catalogue used (USGS ComCat, ISC, national network), magnitude range,
  depth distribution, focal mechanisms and stress regime (`seismotectonics` skill)
- GNSS velocities and strain rates (`gnss-strain` skill); uplift or subsidence
- Volcanic activity and monitoring, where relevant

**Step 3: Activity (glaciological targets)**
- Ice thickness and bed (BedMachine version), surface elevation and its change
  (ICESat/ICESat-2, REMA/ArcticDEM)
- Ice velocity and acceleration (ITS_LIVE, MEaSUREs), grounding-line position and
  retreat, calving-front and ice-shelf state, crevasse and damage evolution
- Ocean and atmospheric forcing (warm-water intrusion, basal melt rates)
- Mass balance and sea-level contribution, with method (input–output, altimetry, gravimetry)
- Use `ice-sheet-data` and `crevasse-and-fracture-mapping` skills for any new analysis

**Step 4: Write `waypoints/geophysics_dynamics.json`**
Follow `references/waypoint-schemas.md`.

## Guidance

- Every rate or velocity carries its period of observation and uncertainty
- Name the dataset version and access date for any value you computed yourself
- Use parallel subagents: literature, data portals, and (if asked) a quick
  quantitative check with the data skills
