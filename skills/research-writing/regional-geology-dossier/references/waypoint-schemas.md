# Waypoint file schemas

These define the structure of each `<workdir>/waypoints/*.json` file. The
phase reference files point here for output formats. Every `sources` entry
follows the citation requirements in `00-research-standards.md`
(`source_url`, `source_type`, `quote`).

## progress.json — Loop control

```json
{"complete": false, "output_file": null, "current_phase": "meta_initialization",
 "iteration_notes": "What was accomplished this iteration"}
```

When complete:
```json
{"complete": true, "output_file": "regional_dossier_report.md", "current_phase": "synthesis"}
```

## meta.json — Target identity (phase 1)

```json
{
  "target_name": "...",
  "kind": "crustal_unit | active_system | glaciological_target",
  "synonyms": ["..."],
  "name_status": "formal | informal | contested",
  "first_use_reference": "... or null",
  "parent_units": ["..."],
  "child_units": ["..."],
  "boundaries": [{"side": "...", "nature": "suture | shear zone | unconformity | grounding line | ...", "source": "..."}],
  "bbox_wgs84": [lon_min, lat_min, lon_max, lat_max],
  "projection_epsg": 4326,
  "literature_landscape": {"n_hits": 0, "year_range": [0, 0], "top_cited": ["doi", "..."], "latest_review": "doi or null"},
  "notes": "Caveats about the name or extent"
}
```

## setting_stratigraphy.json — Sections 1–2

```json
{
  "subsections": {
    "present_setting":   {"content": "...", "sources": [...], "coverage": "covered|partial|missing"},
    "tectonic_evolution":{"content": "...", "models": [{"name": "...", "evidence": "...", "sources": [...]}], "coverage": "..."},
    "units":             {"content": "...", "unit_table": [{"unit": "...", "lithology": "...", "thickness": "...", "age": "...", "contacts": "...", "source": "..."}], "coverage": "..."},
    "deformation":       {"content": "...", "sources": [...], "coverage": "..."},
    "correlations":      {"content": "...", "sources": [...], "coverage": "..."}
  },
  "gaps": ["..."]
}
```

## petrology_geochronology.json — Sections 3–4

```json
{
  "subsections": {
    "rock_types":   {"content": "...", "sources": [...], "coverage": "..."},
    "geochemistry": {"content": "...", "sources": [...], "coverage": "..."},
    "isotopes":     {"content": "...", "sources": [...], "coverage": "..."},
    "cooling_exhumation": {"content": "...", "sources": [...], "coverage": "..."}
  },
  "pt_table":  [{"sample": "...", "unit": "...", "P": "value ± unc (unit)", "T": "value ± unc (°C)", "method": "...", "database": "... or null", "source": "..."}],
  "age_table": [{"event": "...", "age_ma": 0.0, "unc": 0.0, "unc_level": "2s|1s", "system": "U-Pb", "mineral": "zircon", "method": "LA-ICP-MS", "interpretation": "crystallization|metamorphism|cooling|max depositional", "sample": "...", "source": "..."}],
  "compiled_data_queries": [{"database": "GEOROC", "date": "YYYY-MM-DD", "filters": "...", "n": 0}],
  "gaps": ["..."]
}
```

## geophysics_dynamics.json — Section 5

```json
{
  "subsections": {
    "deep_structure": {"content": "...", "sources": [...], "coverage": "..."},
    "seismicity_stress": {"content": "...", "sources": [...], "coverage": "..."},
    "geodesy": {"content": "...", "sources": [...], "coverage": "..."},
    "ice_dynamics": {"content": "...", "sources": [...], "coverage": "..."},
    "mass_balance_forcing": {"content": "...", "sources": [...], "coverage": "..."}
  },
  "datasets_used": [{"name": "...", "version": "...", "doi_or_url": "...", "accessed": "YYYY-MM-DD"}],
  "gaps": ["..."]
}
```
Subsections that do not apply to the target kind are kept with `"coverage": "not_applicable"`.

## sources_evaluated.json — All sources consulted

```json
{"sources": [{"url": "...", "source_type": "...", "date_accessed": "...", "result": "success|failed|partial"}]}
```

## regional_dossier_report.md / research_output.json

Final Markdown report and consolidated structured output (both written to
`waypoints/` in the synthesis phase). See `references/05-synthesis.md`.
