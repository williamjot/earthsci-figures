# Phase 5 — Synthesis

**When:** `waypoints/geophysics_dynamics.json` exists.

## Objective

Read all waypoint files and write the final Markdown report. Also write
`research_output.json` for downstream consumers.

## Output structure

**Final Output**: `waypoints/regional_dossier_report.md`

```markdown
# Regional Geology Dossier: [Name]

**Kind**: [crustal unit | active system | glaciological target]
**Location**: [bounding box / centre coordinates, frame]
**Parent unit**: [parent name, or "Root"]
**Status of the name**: [formal | informal | contested]

## Summary
[One paragraph: what it is, how it formed, what it is doing now, the main open question]

## 1. Definition, Boundaries & Tectonic Setting
### 1.1 Definition and Boundaries
### 1.2 Present-day Setting
### 1.3 Tectonic Evolution (competing models)

## 2. Stratigraphy & Structure
### 2.1 Units (table: unit, lithology, thickness, age, contacts)
### 2.2 Deformation History
### 2.3 Correlations

## 3. Petrology & Geochemistry
### 3.1 Rock Types and Assemblages
### 3.2 P–T Conditions and Paths (table)
### 3.3 Geochemical and Isotopic Signatures

## 4. Geochronology
### 4.1 Age Framework (table)
### 4.2 Cooling and Exhumation

## 5. Geophysics & Present-day Dynamics
### 5.1 Deep Structure
### 5.2 Activity (seismicity, GNSS, volcanism | ice flow, mass balance, damage)

## 6. Open Questions
### 6.1 Unresolved Debates
### 6.2 Data Gaps and Suggested Work

## Appendix: Sources
[Numbered list of every source consulted, grouped under bold subheadings by
source type. Numbering is continuous across groups. Title is the hyperlink;
accessed date closes the entry.]
```

## Actions

**Step 1: Load all waypoint data**
- Read `meta.json`, `setting_stratigraphy.json`, `petrology_geochronology.json`,
  `geophysics_dynamics.json`, `sources_evaluated.json`
- If writing reveals a missing value for a field already in a waypoint, one
  targeted fetch to fill it is fine; record the new source in
  `sources_evaluated.json`. Do not open new research threads.

**Step 2: Write `waypoints/regional_dossier_report.md`**

CRITICAL: Write to `<workdir>/waypoints/regional_dossier_report.md` (inside waypoints/).

*Sections 1–3*: Narrative prose with inline citations. Be specific with numbers
(ages with uncertainty, P–T, thicknesses). Coverage status belongs in
`research_output.json`, not the prose; in the report only name what is partial
or missing.

*Section 4*: The age table is the backbone; prose explains what each age dates
and where ages conflict.

*Section 6*: Each open question names the competing positions, the evidence for
each, and the observation that would discriminate between them.

*Figures*: Only generate a chart or map when it shows a relationship or
distribution prose cannot (location map, age-probability plot, P–T path
compilation, velocity-change map). Use the `geo-maps` and `figure-style` skills.
Give each a one-line caption naming the data source. After rendering, `Read`
the image and check: does it tell the reader something the prose does not? Are
title, axes with units, scale bar / north arrow (maps) and legend present and
legible? If any answer is no, delete the figure rather than regenerating.

**Step 3: Write `waypoints/research_output.json`**
```json
{
  "target_name": "...",
  "kind": "...",
  "meta": {...},
  "setting_stratigraphy": {...},
  "petrology_geochronology": {...},
  "geophysics_dynamics": {...},
  "sources_evaluated": [...],
  "coverage_summary": {
    "setting_stratigraphy": {"covered": [...], "partial": [...], "missing": [...]},
    "petrology_geochronology": {"covered": [...], "partial": [...], "missing": [...]},
    "geophysics_dynamics": {"covered": [...], "partial": [...], "missing": [...]}
  }
}
```

**Step 4: Mark complete**

CRITICAL: Write `waypoints/regional_dossier_report.md` FIRST, then this step.

```json
{"complete": true, "output_file": "regional_dossier_report.md", "current_phase": "synthesis"}
```

## Guidance

- Final report is narrative prose with inline citations
- Follow `references/06-writing-style.md` for source attribution
- Be explicit about gaps, data quality and contested interpretations
- For an inactive ancient unit, Section 5.2 may be one sentence; that is correct
