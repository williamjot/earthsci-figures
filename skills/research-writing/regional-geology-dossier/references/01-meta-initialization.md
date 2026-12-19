# Phase 1 — Meta initialization

**When:** first phase, or `waypoints/meta.json` doesn't exist.

## Objective

Resolve the target's identity and gather basic context. This is the
foundation for all subsequent phases.

## Actions

**Step 1: Setup**
```bash
mkdir -p "<workdir>/waypoints"
```

**Step 2: Resolve target identity**
- Search the literature and the national geological survey for the name to confirm:
  - Kind of target (crustal unit, active system, glaciological target; see SKILL.md)
  - Formal name, synonyms and former names (names change between authors and decades; tabulate the equivalences)
  - Who defined it and where (first-use reference, if retrievable)
  - Whether it is a formally established unit, an informal working name or contested
- Location: coordinates or bounding box (WGS84) and the countries / sectors it spans.
  For Antarctica and Greenland, also give the polar-stereographic frame you will use
  (EPSG:3031 / EPSG:3413).

**Step 3: Establish hierarchy and boundaries**
- Parent unit(s) and child units (e.g. province → belt → terrane → complex)
- What defines each boundary (suture, shear zone, unconformity, drainage divide,
  grounding line) and the source for it
- Neighbouring units it is commonly compared with or correlated to (e.g. across an ocean)

**Step 4: Quick literature landscape scan**
- `search_openalex` on the target name (and synonyms); record the number of hits,
  the year range, the 5–10 most cited works and the most recent review
- Note which subfields dominate (structural, geochronology, geophysics, glaciology)
  — this tells you how mature each later phase will be

**Step 5: Write outputs**
- Write `waypoints/meta.json` with the target identity
- Initialize `waypoints/sources_evaluated.json`

## Guidance

- This phase should complete in a single iteration
- If the name is informal or contested, say so clearly: it affects every
  downstream section (data may be scattered under other names)
- Never construct coordinates from memory: take them from a source or from a
  dataset you queried, and cite it
- Output format: see `references/waypoint-schemas.md` for `meta.json`
