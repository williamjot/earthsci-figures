# `earthsci-skills` — Agent Skills for the Earth Sciences

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![R](https://img.shields.io/badge/R-%E2%89%A5%204.2-276DC3.svg)](https://www.r-project.org/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-009E73.svg)](python/svg_engine.py)

An open-source collection of **AI agent skills** (Claude, Claude Code and other agents that read `SKILL.md`) for research across the Earth sciences, mainly **petrology and geochemistry, geochronology, geodynamics, tectonics and glaciology**, plus a dual-engine **R + Python SVG figure library** for publication figures and 2D/3D conceptual block diagrams.

The life-science skill set that ships with Claude Science was used as the template: each geoscience skill follows one original skill's frontmatter, section layout, tone and rigour rules (no invented citations or data, uncertainties with every number, explicit verification steps). Only the domain content was replaced. [`NOTICE`](NOTICE) lists which original each skill follows.

> Independent community project. **Not** an official Anthropic product and not endorsed by Anthropic. "Claude" and "Claude Science" are Anthropic product names.

*Versão em português mais abaixo.*

---

## Skills, organized by purpose

```text
skills/
├── figures/            publication figures, diagrams and maps
├── data-analysis/      analysing geochemical, structural, geophysical and ice data
├── modelling/          thermodynamic, geodynamic, plate and ice-flow models
├── data-access/        finding and downloading datasets
├── research-writing/   literature reviews and regional dossiers
└── compute/            software environments
```

### `skills/figures/`
| Skill | What it does |
|---|---|
| `earthsci-figures` | Dual-engine pipeline: Nature-family R figures plus pure-SVG 2D cross-sections and 3D block diagrams, using the library in `R/` and `python/` (see [Figure library](#figure-library) below) |
| `geo-figure-r` | Petrology, tectonics and glaciology diagrams in R (ggplot2 + patchwork) with Python equivalents side by side: TAS, Harker, REE and spider diagrams, Eu/Eu*, ternaries, isochrons (York regression), P–T paths, rose diagrams, time series with uncertainty bands |
| `geo-figure-style` | Publication figure checklist (correctness, legibility, colour, export) with geoscience conventions |
| `geo-maps` | Publication maps and sections with PyGMT and cartopy; polar stereographic projections (EPSG:3031/3413); Crameri colour maps |

### `skills/data-analysis/`
| Skill | What it does |
|---|---|
| `geochem-data-analysis` | Compositional data analysis (log-ratios), normalisation, outliers, clustering, REE/spider/TAS with pyrolite |
| `geochronology` | U–Pb, Ar–Ar, isochrons, detrital zircon, thermochronology and diffusion chronometry (IsoplotR) |
| `mineral-formula-recalc` | Mineral structural formulae, Fe³⁺ by charge balance, analysis quality filters |
| `geothermobarometry` | P–T–H₂O from mineral and mineral–melt compositions with Thermobar; equilibrium tests and error propagation |
| `structural-geology` | Stereonets (mplstereonet), fault-slip and paleostress inversion, strain, kinematics |
| `seismotectonics` | Earthquake catalogues (ObsPy FDSN), completeness and b-value, focal mechanisms, stress |
| `gnss-strain` | GNSS time series, reference frames, Euler poles, strain-rate fields |
| `crevasse-and-fracture-mapping` | Strain rates from ice-velocity grids, fracture criteria, damage, crevasse and calving-front mapping |

### `skills/modelling/`
| Skill | What it does |
|---|---|
| `phase-equilibria` | Pseudosections and assemblage modelling with MAGEMin and Perple_X (notes on THERMOCALC, Theriak-Domino) |
| `magma-modelling` | Crystallization, melting and decompression paths with MELTS via PetThermoTools; trace-element fractionation |
| `geodynamic-modelling` | ASPECT, LaMEM, Underworld3: scaling, rheology, boundary conditions, benchmarks, resolution tests |
| `plate-reconstruction` | GPlately / pyGPlates with EarthByte plate models: reconstructing samples, plate-boundary kinematics |
| `lithosphere-flexure-thermal` | Geotherms, yield-strength envelopes, flexure, first-order glacial isostatic adjustment |
| `ice-flow-modelling` | Glen's law, SIA/SSA/Stokes, sliding laws, inversions, grounding lines; PISM, Elmer/Ice, ISSM, icepack, Úa |

### `skills/data-access/`
| Skill | What it does |
|---|---|
| `geo-data-sources` | GEOROC, EarthChem, Macrostrat, national geological surveys, ETOPO/GEBCO, World Stress Map, Slab2 |
| `ice-sheet-data` | BedMachine, ITS_LIVE, MEaSUREs, REMA/ArcticDEM, ICESat-2 (earthaccess, icepyx), satellite imagery |

### `skills/research-writing/`
| Skill | What it does |
|---|---|
| `geo-literature-review` | Grounded literature reviews with a self-contained Crossref/OpenAlex helper script |
| `regional-geology-dossier` | Five-phase, resumable research dossier on a terrane, orogen, basin, volcano or glacier |

### `skills/compute/`
| Skill | What it does |
|---|---|
| `geo-compute-env` | Conda environment for the geoscience stack, smoke test, R and Julia stacks, containers |

---

## Install

- **Claude apps (claude.ai / desktop)**: zip one skill folder (for example `skills/modelling/phase-equilibria/`) and upload it in Customize → Skills → Upload skill.
- **Claude Code**: copy the skill folders you want into `~/.claude/skills/` (personal) or `.claude/skills/` inside a project. The purpose folders are only for browsing; copy the skill folder itself, not `skills/modelling/`.
- **Other agents** (Codex, Antigravity, ...): copy the skill folders into the agent's skills directory, e.g. `.agents/skills/`.

The skills do not install Python, R or Julia packages themselves; see `geo-compute-env`.

## Verification status (checked 2026-12-19)

- Package names checked on PyPI: Thermobar 1.0.75, PetThermoTools 1.3.12 (import `petthermotools`), pyrolite 0.3.10, mplstereonet 0.6.3, gplately 2.0.0, pygplates 1.1.0, plate-model-manager 1.4.0, icepyx 2.0.2, obspy 1.5.2, cmcrameri 2.0.2, pygmt 0.19.0, oggm 1.6.3, itslive 0.7.4. `underworld3` is not on PyPI (conda or source install).
- Functions used in the skills checked by import in a clean environment: Thermobar, PetThermoTools, pyrolite, mplstereonet, ObsPy, earthaccess, icepyx, GPlately.
- Executed: a Thermobar cpx-only P–T calculation, a stereonet, pyrolite diagrams, a full GPlately run (model download, point reconstruction, subduction-zone tessellation), the literature helper against live Crossref/OpenAlex, the `geo-figure-r` 8-panel test figure (R 4.6, ggplot2 4.x; York regression recovered a synthetic 1200 Ma Rb–Sr isochron as 1191 ± 18 Ma, MSWD 1.02), and every self-written helper against synthetic cases with known answers.
- **Not executed**: MAGEMin_C (Julia), IsoplotR (R), PyGMT and cartopy plotting, MELTS calculations (need alphaMELTS for Python), and the install routes of ASPECT, PISM, Elmer/Ice, ISSM and icepack. Each skill's `metadata.verification` field says what was and was not checked.
- No dataset URL is hard-coded: the skills tell the agent to take links from provider pages at run time and to record dataset versions.

Not reproduced from Claude Science, because they depend on that app's internal services: figure-composer, paper-narrative, pdf-explore, remote-compute-ssh, remote-compute-modal, managed-model-endpoints, using-model-endpoint, customize, self-awareness, product-self-knowledge. skill-creator is published separately by Anthropic.

---

## Figure library

The `earthsci-figures` skill is backed by a dual-engine plotting library in this repository: R (`R/style_earthsci.R`, `R/schematics_helpers.R`) for quantitative figures and Python pure-vector SVG (`python/svg_engine.py`) for 2D cross-sections and 3D block diagrams, with worked examples in `examples/`, notebooks in `notebooks/` and rendered outputs in `gallery/`.

### Why Dual-Engine (R + Python SVG)?

- **Engine 1 — R (`R/style_earthsci.R`, `ggplot2` + `patchwork`)**: handles statistical graphics, spatial fields with Benjamini–Hochberg FDR stippling (`fdr_mask()`), autocorrelated time series with AR(1) $n_{\text{eff}}$ CIs (`trend_neff()`), strictly rectangular USGS stratigraphic columns + chemostratigraphy, TAS/REE/EPMA plots, hydrographs, and tidy `*_source_*.csv` exports.
- **Engine 2 — Python Pure Vector SVG (`python/svg_engine.py`)**: builds local-to-regional **2D conceptual cross-sections** and **3D oblique block diagrams** (`Block3D`) with native `<linearGradient>`, USGS lithologic `<pattern>` fills, shaded mountains, translucent water, numbered synthesis badges, zoom insets, and 3D compasses — exporting infinitely scalable `.svg` files editable in Illustrator/Inkscape plus 300/600-dpi PNGs via `R::magick`.


### Gallery (5 Earth & Environmental Disciplines × 3 Publication Figures = 15 Benchmarks)

Every discipline includes a **Quantitative R Figure**, a **2D Conceptual Cross-Section (SVG)**, and a **3D Oblique Block Diagram (SVG)** — all documented inline inside `notebooks/`:

#### 1. Climate & Cryosphere ([Notebook](notebooks/01_climate_cryosphere.ipynb) | [R Data](examples/01_climate_cryosphere_data.R) | [2D/3D SVG](examples/01_climate_cryosphere_models_svg.py))
| Quantitative Figure (R) | 2D Ice–Ocean Model (SVG) | 3D Oblique Block (SVG) |
|---|---|---|
| ![Climate data](gallery/fig01_climate_cryosphere_data_preview.png) | ![Climate 2D](gallery/fig01_climate_model_2d_preview.png) | ![Climate 3D](gallery/fig01_climate_block_3d_preview.png) |

#### 2. Sedimentology & Integrated Stratigraphy ([Notebook](notebooks/02_sedimentology_stratigraphy.ipynb) | [R Data](examples/02_sedimentology_stratigraphy_data.R) | [2D/3D SVG](examples/02_sedimentology_stratigraphy_models_svg.py))
| Quantitative Figure (R — Rectangular Log + $\delta^{13}\text{C}$/TOC) | 2D Source-to-Sink Model (SVG) | 3D Fan-Delta & Lake Block (SVG) |
|---|---|---|
| ![Sedimentology data](gallery/fig02_sedimentology_stratigraphy_data_preview.png) | ![Sedimentology 2D](gallery/fig02_sedimentology_model_2d_preview.png) | ![Sedimentology 3D](gallery/fig02_sedimentology_block_3d_preview.png) |

#### 3. Igneous Petrology & Volcanology ([Notebook](notebooks/03_igneous_petrology.ipynb) | [R Data](examples/03_igneous_petrology_data.R) | [2D/3D SVG](examples/03_igneous_petrology_models_svg.py))
| Quantitative Figure (R — TAS + REE + EPMA) | 2D Transcrustal System (SVG) | 3D Volcanic Arc Block (SVG) |
|---|---|---|
| ![Petrology data](gallery/fig03_igneous_petrology_data_preview.png) | ![Petrology 2D](gallery/fig03_igneous_model_2d_preview.png) | ![Petrology 3D](gallery/fig03_igneous_block_3d_preview.png) |

#### 4. Ecology & Environmental Science ([Notebook](notebooks/04_ecology_environmental.ipynb) | [R Data](examples/04_ecology_environmental_data.R) | [2D/3D SVG](examples/04_ecology_environmental_models_svg.py))
| Quantitative Figure (R — Gatti et al. *Nature* style) | 2D Forest Carbon Balance (SVG) | 3D Forest–Atmosphere Block (SVG) |
|---|---|---|
| ![Ecology data](gallery/fig04_ecology_environmental_data_preview.png) | ![Ecology 2D](gallery/fig04_ecology_model_2d_preview.png) | ![Ecology 3D](gallery/fig04_ecology_block_3d_preview.png) |

#### 5. Hydrology & Hydrogeology ([Notebook](notebooks/05_hydrology_hydrogeology.ipynb) | [R Data](examples/05_hydrology_hydrogeology_data.R) | [2D/3D SVG](examples/05_hydrology_hydrogeology_models_svg.py))
| Quantitative Figure (R — Jasechko et al. *Nature* style) | 2D Regional Aquifer Section (SVG) | 3D Catchment & Aquifer Block (SVG) |
|---|---|---|
| ![Hydrology data](gallery/fig05_hydrology_hydrogeology_data_preview.png) | ![Hydrology 2D](gallery/fig05_hydrology_model_2d_preview.png) | ![Hydrology 3D](gallery/fig05_hydrology_block_3d_preview.png) |


### What Can You Use From This Repository & How?

Released under the **MIT License**, anyone can use `earthsci-figures` in **four independent ways**:

1. **As an AI Agent Skill (`skills/figures/earthsci-figures/`)**: Copy into `.agents/skills/earthsci-figures/` (Antigravity / Codex) or `.claude/skills/earthsci-figures/` (Claude Code). Your coding agent will draft a *Figure Contract*, build *Nature*-family R plots and pure-SVG 2D/3D block diagrams, run statistical integrity checks (`trend_neff`, `fdr_mask`), export `*_source_*.csv`, and inspect every rendered 300-dpi PNG for overlaps.
2. **As a Drop-In R Plotting Library (`R/style_earthsci.R` + `R/schematics_helpers.R`)**: `source()` directly into your own research scripts to gain `theme_earthsci()`, `ticks_in()`, colourblind-safe palettes (`pal_okabe`, `pal_seq`, `pal_div`), `halo_text()`, `trend_neff()`, `fdr_mask()`, USGS vector lithology fills, and `save_earthsci()`.
3. **As a Pure-SVG 2D/3D Scientific Illustration Engine (`python/svg_engine.py`)**: Import `SVG`, `Block3D`, and `pchip` to generate publication-grade geological/environmental 2D cross-sections and 3D oblique block diagrams from reproducible code (`python examples/02_sedimentology_stratigraphy_models_svg.py [2d|3d|all]`), editable afterwards in Illustrator or Inkscape.
4. **As Ready-to-Adapt Templates & Teaching Notebooks (`examples/` & `notebooks/`)**: Swap the synthetic data block in any script/notebook for your own `read.csv()` dataset, or open the `.ipynb` notebooks directly on GitHub for courses in scientific visualization and reproducible geosciences.

### Quick start (figure engine)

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

### Repository structure

```text
earthsci-skills/
├── skills/            AI agent skills, one folder per purpose (see above)
├── R/                 Nature-family ggplot2 theme, palettes, stats, export, lithology patterns
├── python/            Pure vector SVG engine + Block3D for 2D/3D models
├── examples/          R data scripts + Python 2D/3D SVG model scripts
├── notebooks/         Jupyter notebooks with every gallery figure
├── gallery/           Rendered .svg, .pdf, previews + source_data/*.csv
├── scripts/           Notebook build script
├── LICENSE            MIT
├── LICENSES/          Apache-2.0 text for the adapted skill material
└── NOTICE             Attribution for skills adapted from Claude Science
```

---

## License

The repository is released under the **MIT License** (see [LICENSE](LICENSE)). Some skill files adapt material from Claude Science skills that declare `license: Apache-2.0`; those files remain under Apache-2.0 (text in [`LICENSES/Apache-2.0.txt`](LICENSES/Apache-2.0.txt)), were modified, and are listed in [`NOTICE`](NOTICE). Each adapted skill also says so in `metadata.adapted-from`. No code from the Claude Science app is included; all helper scripts were written independently.

---

## Português

**earthsci-skills** é uma coleção aberta de skills para agentes de IA (Claude, Claude Code e outros que leem `SKILL.md`) voltada à pesquisa em ciências da Terra, principalmente **petrologia e geoquímica, geocronologia, geodinâmica, tectônica e glaciologia**. O repositório também traz uma biblioteca de figuras em R + Python SVG para gráficos de publicação e blocos-diagrama 2D/3D.

As skills seguem como molde o conjunto de ciências da vida que vem com o Claude Science: cada uma mantém o cabeçalho, a ordem das seções, o tom e as regras de rigor da original (nada de citações ou dados inventados, incerteza em todo número, passos de verificação). Só o conteúdo de domínio foi trocado. O `NOTICE` diz qual original cada skill segue.

**Pastas por propósito** (em `skills/`):
- `figures/`: figuras, diagramas e mapas (earthsci-figures, geo-figure-r, geo-figure-style, geo-maps)
- `data-analysis/`: análise de dados geoquímicos, estruturais, geofísicos e de gelo
- `modelling/`: modelos termodinâmicos, geodinâmicos, de placas e de fluxo de gelo
- `data-access/`: busca e download de dados
- `research-writing/`: revisão de literatura e dossiês regionais
- `compute/`: ambientes de software

**Instalação**
- Apps do Claude (claude.ai / desktop): compacte a pasta de uma skill em zip e envie em Customize → Skills → Upload skill.
- Claude Code: copie as pastas das skills para `~/.claude/skills/` ou para `.claude/skills/` dentro de um projeto (a pasta da skill, não a pasta de propósito).

**Verificação**: veja a seção em inglês acima. Cada skill diz o que foi e o que não foi testado no campo `metadata.verification`.

**Licença**: MIT para o repositório. Os trechos adaptados de skills do Claude Science marcadas como Apache-2.0 continuam sob Apache-2.0, com o texto da licença em `LICENSES/` e a lista no `NOTICE`.

É um projeto independente da comunidade, **não** um produto oficial da Anthropic.
