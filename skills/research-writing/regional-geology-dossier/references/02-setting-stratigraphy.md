# Phase 2 — Tectonic setting & stratigraphy

**When:** `waypoints/meta.json` exists, `waypoints/setting_stratigraphy.json` doesn't.

## Objective

Establish what the target is made of and how it is arranged: tectonic setting
and evolution, stratigraphy, structure. Covers report Sections 1 and 2.

## Actions

**Step 1: Tectonic setting and evolution**
- Present-day plate-tectonic position (plate, boundary type, distance to boundary)
- Past settings through time (rift, passive margin, arc, back-arc, collision,
  intraplate); the competing models where they exist, each with its key evidence
- Use plate reconstructions (`plate-reconstruction` skill) only as context, citing the model used

**Step 2: Stratigraphy / tectonostratigraphy**
- Units from oldest to youngest (or structurally lowest to highest) with lithology,
  thickness, contacts, depositional or emplacement setting
- For glaciological targets: bed geology and sediments, bed topography (from
  BedMachine or radar papers), and any marine sediment record
- Correlation with neighbouring units, with its basis (ages, detrital zircon, fossils)

**Step 3: Structure and deformation**
- Deformation phases (D1, D2…) with style, kinematics, metamorphic grade and age constraints
- Major shear zones and faults: geometry, sense of shear, timing
- For ice: structural glaciology (foliation, crevasse fields, rifts, shear margins)

**Step 4: Write `waypoints/setting_stratigraphy.json`**
Follow `references/waypoint-schemas.md`.

## Guidance

- Unit names exactly as in the source; when sources use different names, give the
  correspondence table and pick one
- Keep observation and interpretation apart: "mylonitic foliation dipping 40° NW"
  (observation) vs "top-to-SE thrusting" (interpretation, cite who made it)
- Use parallel subagents: one for literature (OpenAlex/Crossref), one for survey maps
  and bulletins (web), one for theses and field guides
