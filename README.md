# `earthsci-figures` — Publication Figures & 2D/3D Conceptual Models for Earth & Environmental Sciences

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![R](https://img.shields.io/badge/R-%E2%89%A5%204.2-276DC3.svg)](https://www.r-project.org/)
[![Python SVG](https://img.shields.io/badge/Python-Pure%20Vector%20SVG%202D%2F3D-009E73.svg)](python/svg_engine.py)

An open-source **AI Agent Skill + Dual-Engine Plotting Library (R `ggplot2` + Python Vector SVG) + Reproducible Jupyter Notebooks** for creating submission-grade **quantitative figures, local-to-regional 2D conceptual cross-sections, and oblique 3D block diagrams** across **Earth & Environmental Sciences** (*Nature*, *Nature Geoscience*, *Nature Water*, *Nature Climate Change*, and *Nature Communications* standards).

---

## Why Dual-Engine (R + Python SVG)?

- **Engine 1 — R (`R/style_earthsci.R`, `ggplot2` + `patchwork`)**: handles statistical graphics, spatial fields with Benjamini–Hochberg FDR stippling (`fdr_mask()`), autocorrelated time series with AR(1) $n_{\text{eff}}$ CIs (`trend_neff()`), strictly rectangular USGS stratigraphic columns + chemostratigraphy, TAS/REE/EPMA plots, hydrographs, and tidy `*_source_*.csv` exports.
- **Engine 2 — Python Pure Vector SVG (`python/svg_engine.py`)**: builds local-to-regional **2D conceptual cross-sections** and **3D oblique block diagrams** (`Block3D`) with native `<linearGradient>`, USGS lithologic `<pattern>` fills, shaded mountains, translucent water, numbered synthesis badges, zoom insets, and 3D compasses — exporting infinitely scalable `.svg` files editable in Illustrator/Inkscape plus 300/600-dpi PNGs via `R::magick`.

---

## Gallery (5 Earth & Environmental Disciplines × 3 Publication Figures = 15 Benchmarks)

Every discipline includes a **Quantitative R Figure**, a **2D Conceptual Cross-Section (SVG)**, and a **3D Oblique Block Diagram (SVG)** — all documented inline inside `notebooks/`:

### 1. Climate & Cryosphere ([Notebook](notebooks/01_climate_cryosphere.ipynb) | [R Data](examples/01_climate_cryosphere_data.R) | [2D/3D SVG](examples/01_climate_cryosphere_models_svg.py))
| Quantitative Figure (R) | 2D Ice–Ocean Model (SVG) | 3D Oblique Block (SVG) |
|---|---|---|
| ![Climate data](gallery/fig01_climate_cryosphere_data_preview.png) | ![Climate 2D](gallery/fig01_climate_model_2d_preview.png) | ![Climate 3D](gallery/fig01_climate_block_3d_preview.png) |

### 2. Sedimentology & Integrated Stratigraphy ([Notebook](notebooks/02_sedimentology_stratigraphy.ipynb) | [R Data](examples/02_sedimentology_stratigraphy_data.R) | [2D/3D SVG](examples/02_sedimentology_stratigraphy_models_svg.py))
| Quantitative Figure (R — Rectangular Log + $\delta^{13}\text{C}$/TOC) | 2D Source-to-Sink Model (SVG) | 3D Fan-Delta & Lake Block (SVG) |
|---|---|---|
| ![Sedimentology data](gallery/fig02_sedimentology_stratigraphy_data_preview.png) | ![Sedimentology 2D](gallery/fig02_sedimentology_model_2d_preview.png) | ![Sedimentology 3D](gallery/fig02_sedimentology_block_3d_preview.png) |

### 3. Igneous Petrology & Volcanology ([Notebook](notebooks/03_igneous_petrology.ipynb) | [R Data](examples/03_igneous_petrology_data.R) | [2D/3D SVG](examples/03_igneous_petrology_models_svg.py))
| Quantitative Figure (R — TAS + REE + EPMA) | 2D Transcrustal System (SVG) | 3D Volcanic Arc Block (SVG) |
|---|---|---|
| ![Petrology data](gallery/fig03_igneous_petrology_data_preview.png) | ![Petrology 2D](gallery/fig03_igneous_model_2d_preview.png) | ![Petrology 3D](gallery/fig03_igneous_block_3d_preview.png) |

### 4. Ecology & Environmental Science ([Notebook](notebooks/04_ecology_environmental.ipynb) | [R Data](examples/04_ecology_environmental_data.R) | [2D/3D SVG](examples/04_ecology_environmental_models_svg.py))
| Quantitative Figure (R — Gatti et al. *Nature* style) | 2D Forest Carbon Balance (SVG) | 3D Forest–Atmosphere Block (SVG) |
|---|---|---|
| ![Ecology data](gallery/fig04_ecology_environmental_data_preview.png) | ![Ecology 2D](gallery/fig04_ecology_model_2d_preview.png) | ![Ecology 3D](gallery/fig04_ecology_block_3d_preview.png) |

### 5. Hydrology & Hydrogeology ([Notebook](notebooks/05_hydrology_hydrogeology.ipynb) | [R Data](examples/05_hydrology_hydrogeology_data.R) | [2D/3D SVG](examples/05_hydrology_hydrogeology_models_svg.py))
| Quantitative Figure (R — Jasechko et al. *Nature* style) | 2D Regional Aquifer Section (SVG) | 3D Catchment & Aquifer Block (SVG) |
|---|---|---|
| ![Hydrology data](gallery/fig05_hydrology_hydrogeology_data_preview.png) | ![Hydrology 2D](gallery/fig05_hydrology_model_2d_preview.png) | ![Hydrology 3D](gallery/fig05_hydrology_block_3d_preview.png) |

---

## What Can You Use From This Repository & How?

Released under the **MIT License**, anyone can use `earthsci-figures` in **four independent ways**:

1. **As an AI Agent Skill (`skills/figures/earthsci-figures/`)**: Copy into `.agents/skills/earthsci-figures/` (Antigravity / Codex) or `.claude/skills/earthsci-figures/` (Claude Code). Your coding agent will draft a *Figure Contract*, build *Nature*-family R plots and pure-SVG 2D/3D block diagrams, run statistical integrity checks (`trend_neff`, `fdr_mask`), export `*_source_*.csv`, and inspect every rendered 300-dpi PNG for overlaps.
2. **As a Drop-In R Plotting Library (`R/style_earthsci.R` + `R/schematics_helpers.R`)**: `source()` directly into your own research scripts to gain `theme_earthsci()`, `ticks_in()`, colourblind-safe palettes (`pal_okabe`, `pal_seq`, `pal_div`), `halo_text()`, `trend_neff()`, `fdr_mask()`, USGS vector lithology fills, and `save_earthsci()`.
3. **As a Pure-SVG 2D/3D Scientific Illustration Engine (`python/svg_engine.py`)**: Import `SVG`, `Block3D`, and `pchip` to generate publication-grade geological/environmental 2D cross-sections and 3D oblique block diagrams from reproducible code (`python examples/02_sedimentology_stratigraphy_models_svg.py [2d|3d|all]`), editable afterwards in Illustrator or Inkscape.
4. **As Ready-to-Adapt Templates & Teaching Notebooks (`examples/` & `notebooks/`)**: Swap the synthetic data block in any script/notebook for your own `read.csv()` dataset, or open the `.ipynb` notebooks directly on GitHub for courses in scientific visualization and reproducible geosciences.

---

## Repository Structure

```text
earthsci-figures/
├── skills/figures/earthsci-figures/ # AI Agent Skill (Antigravity, Claude Code, Codex)
│   ├── SKILL.md                     # Dual-engine workflow, Figure Contract & QA rules
│   └── references/                  # Visual grammar, SVG 2D/3D engine & domain conventions
├── R/
│   ├── style_earthsci.R             # Nature-family ggplot2 theme, ticks, palettes, stats & export
│   └── schematics_helpers.R         # Rectangular USGS lithologic patterns & sedimentary glyphs
├── python/
│   └── svg_engine.py                # Pure vector SVG engine + Block3D + native USGS <pattern>
├── examples/                        # 5 R data scripts + 5 Python 2D/3D SVG model scripts
├── notebooks/                       # 5 Jupyter notebooks (all 15 previews embedded inline)
├── gallery/                         # Rendered .svg, .pdf, _preview.png + source_data/*.csv
└── scripts/build_notebooks.py       # Syncs examples/ + gallery/ into notebooks/
```

---

## Quick Start

```r
# 1. Install R packages
install.packages(c(
  "ggplot2", "patchwork", "dplyr", "tidyr", "tibble",
  "scales", "viridisLite", "RColorBrewer", "svglite", "ragg", "magick"
))
```

```bash
# 2. Install Python dependencies (for 2D/3D SVG models)
pip install numpy scipy

# 3. Run any discipline (data figure + 2D & 3D SVG models)
Rscript examples/02_sedimentology_stratigraphy_data.R
python examples/02_sedimentology_stratigraphy_models_svg.py all   # or: 2d | 3d
```

---

## License

Released under the **MIT License** (see [LICENSE](LICENSE)).
