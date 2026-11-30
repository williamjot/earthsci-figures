# Pure SVG 2D Cross-Sections & 3D Oblique Block Diagrams (`python/svg_engine.py`)

For complex local-to-regional Earth-science models (ice-ocean cavities, fan-delta basins, transcrustal magmatic arcs, forest carbon landscapes, multilayer aquifers), pure vector SVG via `python/svg_engine.py` outperforms squeezed `ggplot2` panels and matches the graphical precision of *Nature* / *Nature Communications* / CorelDRAW figures.

## 1. Core Building Blocks (`python/svg_engine.py`)
- **`SVG(w, h)`**: Canvas in print millimetres (`260 × 122 mm` for 2D profiles; `290 × 174 mm` for 3D blocks).
- **`s.grad(gid, stops, x1, y1, x2, y2)`**: Smooth `<linearGradient>` fills for oceans, geothermal crust gradients, and atmospheric moisture transitions.
- **`s.add_usgs_patterns()`**: Registers native SVG `<pattern>` definitions that tile cleanly at infinite vector zoom:
  - `url(#pat_sand)` — USGS 607 fine sandstone stipple;
  - `url(#pat_congl)` — USGS 601 conglomerate / glutenite;
  - `url(#pat_shale)` — USGS 620 shale / mudstone dashes;
  - `url(#pat_lime)` — USGS 627 limestone brickwork;
  - `url(#pat_base)` — crystalline igneous/metamorphic basement;
  - `url(#pat_aquitard)` — low-permeability clay aquitard;
  - `url(#pat_aquifer)` — saturated sandy aquifer.
- **`Block3D(ox, oy, kx, ks, kz, kd, kdy)`**: Oblique 3D projection mapping `(x, d, z)` → 2D SVG `(X, Y)`, with helper `b.pts(xs, ds, zs)` and perspective angles `b.ang_x`, `b.ang_d`.
- **Annotation primitives**: `s.callout()` (fine leader line + optional anchor dot), `s.badge()` (Smith et al. numbered circles), `s.zone_bar()` (colour-coded domain strip beneath 2D profiles), `s.compass_3d()` (perspective N-S/E-W arrow cross), `s.satellite()`.
- **Export (`s.save(out_stem, preview_dpi=300, write_600dpi=False)`)**: Writes editable `.svg` (Arial text) and rasterises crisp `.png` previews via `R::magick`.

## 2. Painter's Algorithm (3D Drawing Order)
Always draw 3D block layers strictly back-to-front so geometry self-occludes cleanly:
1. Back/right deep slab faces and far-side water/bedrock;
2. Topographic/water top surface + relief mountains (lit vs. shaded faces) + channels/floes/canopy;
3. Translucent water surfaces and submerged features (iceberg keels, sandbars);
4. Front cut face (`d = 0`) and right cut face (`x = L`) with USGS `<pattern>` strata and flow plumes;
5. Projected base zone strip, numbered badges, outer callouts, left synthesis legend, and bottom-left zoom insets (`inset` box linked by a fine dashed callout line).

## 3. CLI Standard (Adopted Across All 5 Domains)
Every `examples/*_models_svg.py` script supports:
```bash
python examples/02_sedimentology_stratigraphy_models_svg.py 2d
python examples/02_sedimentology_stratigraphy_models_svg.py 3d
python examples/02_sedimentology_stratigraphy_models_svg.py all
```
