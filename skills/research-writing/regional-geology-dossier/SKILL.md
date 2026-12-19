---
name: regional-geology-dossier
description: >
  Generate a sourced research dossier on a geological region, terrane, orogen,
  basin, volcanic system or glacier/ice-stream catchment. Covers definition
  and boundaries, tectonic setting and evolution, stratigraphy and lithology,
  geochronology, petrology and geochemistry, geophysics and present-day
  dynamics, and the open scientific questions. Runs in five resumable phases
  with waypoint files and strict anti-fabrication rules.
license: Apache-2.0
metadata:
  display-name: Regional geology dossier
  adapted-from: indication-dossier (Claude Science bundled skill, Apache-2.0)
---

# Regional Geology Dossier

Produces a structured research dossier on a single geological target, framed
as a **system with a history**: where it is, what it is made of, how and when
it formed, what it is doing now, and what is still unresolved. Runs as five
phases that write resumable waypoint files; after a brief identity check at
the end of Phase 1, the remaining phases run straight through.

## Framing

**Think of the target as a system with boundaries and a history.** Ask "What
are its boundaries and what defines them?" not just "What is this place?";
"What sequence of events built it, and what dates each event?" not "What
rocks are there?"; nesting: "the Lewisian Complex is part of the North Atlantic
Craton"; "the Himalayan Main Central Thrust zone is part of the Himalayan orogen".

Targets come in different kinds and the dossier adapts:
- **Crustal unit** (terrane, orogen, craton, basin, igneous province): emphasis
  on stratigraphy, geochronology, P–T–t paths, tectonic setting.
- **Active system** (volcano, plate boundary, fault zone, rift): add present-day
  geophysics, seismicity, GNSS, hazards.
- **Glaciological target** (ice stream, glacier, ice shelf, catchment): replace
  stratigraphy with bed topography and geology, and give priority to ice
  dynamics, mass balance, ocean forcing, grounding-line history and damage.

Some names are informal or contested (e.g. a terrane whose existence is
debated, a "unit" defined only in one thesis). Note this explicitly, as it
determines which sources count as authoritative.

## Inputs

- **`target`** (required) — name of the region or system (e.g. "Grenville Province",
  "Pilbara Craton", "Jakobshavn Isbræ", "Aletsch Glacier", "Deccan Traps", "Etna").
- **`additional_context`** (optional) — focus areas (e.g. "metamorphic P–T
  paths", "calving-front retreat since 2000"), time window, parent unit.
- **`workdir`** (optional) — where to write waypoints and the final report.
  Defaults to `./do_not_commit/regional-geology-dossier-<slug>/`.

## Tools this skill expects

| Purpose | Tool |
|---|---|
| Literature | `geo-literature-review` helpers (`search_openalex`, `crossref_lookup`, `verify_dois`), literature MCPs if connected |
| Compiled data | `geo-data-sources` skill (GEOROC, EarthChem/PetDB, Macrostrat, USGS/ISC catalogues, BedMachine, ITS_LIVE) |
| Web | `WebSearch`, `WebFetch`: national survey maps and bulletins, theses, field guides |
| Documents | `WebFetch` for remote PDFs; `Read` for local PDFs |
| Maps | `geo-maps` skill for location and compilation maps |
| Subagents | `Agent` for parallel evidence gathering |

If a listed connector isn't available, say so and fall back to `WebSearch`
against the underlying public source.

## Output layout

```
<workdir>/
└── waypoints/
    ├── progress.json                 # loop control
    ├── meta.json                     # phase 1
    ├── setting_stratigraphy.json     # phase 2
    ├── petrology_geochronology.json  # phase 3
    ├── geophysics_dynamics.json      # phase 4
    ├── sources_evaluated.json
    ├── research_output.json          # phase 5 — structured output
    └── regional_dossier_report.md    # phase 5 — the deliverable
```

Schemas for every waypoint file are in `references/waypoint-schemas.md`.
Waypoints are the resumable state. If the workdir already has waypoints, read
them, summarize what's done, and ask which phase to resume from.

## Before starting

Read `references/00-research-standards.md`. It governs sourcing and the
anti-fabrication rules for every phase. Then create `<workdir>/waypoints/`.

## Workflow

After each phase, write the waypoint file and emit a ≤200-word summary of what
you found and what's uncertain, then proceed directly to the next phase. The
one exception is Phase 1: after writing `meta.json`, show the resolved target
identity (name, kind, boundaries, parent unit, location) and call `ask_user`
with options **Proceed** / **Revise identity** / **Stop**, so a misread name
can be caught before the expensive phases run. If `ask_user` is unavailable,
state "proceeding on this interpretation; interrupt now to correct it" and
continue.

### Phase 1 — Meta initialization

Read `references/01-meta-initialization.md`. Resolve the target identity:
kind, formal name and synonyms, boundaries, coordinates or bounding box,
parent and child units, and how firmly the unit is established. Run a quick
literature landscape scan. Write `waypoints/meta.json`.

### Phase 2 — Tectonic setting & stratigraphy

Read `references/02-setting-stratigraphy.md`. Establish the tectonic setting
and evolution, lithostratigraphy or tectonostratigraphy, structure and
deformation phases. Write `waypoints/setting_stratigraphy.json`.

### Phase 3 — Petrology, geochemistry & geochronology

Read `references/03-petrology-geochronology.md`. Compile rock types and
mineral assemblages, P–T(–t) estimates, geochemical and isotopic signatures,
and the age framework. Write `waypoints/petrology_geochronology.json`.

### Phase 4 — Geophysics & present-day dynamics

Read `references/04-geophysics-dynamics.md`. Compile crustal and lithospheric
structure, seismicity and focal mechanisms, GNSS, heat flow, gravity and
magnetics; for glaciological targets, ice thickness and bed, velocity and its
change, mass balance, grounding line and damage. Write
`waypoints/geophysics_dynamics.json`.

### Phase 5 — Synthesis

Read `references/05-synthesis.md` and `references/06-writing-style.md`. Read
all consolidated waypoint files. Write `waypoints/regional_dossier_report.md`
and `waypoints/research_output.json`. No new research threads in this phase;
a single targeted fetch to fill a specific missing value in an existing field
is allowed. Anything broader, name as a gap.

## Resuming

If invoked with a `workdir` that already contains waypoints: list which phases
are complete (waypoint file exists and is non-empty), show the meta summary,
and ask the user which phase to run next. Never overwrite an existing waypoint
without confirmation.
