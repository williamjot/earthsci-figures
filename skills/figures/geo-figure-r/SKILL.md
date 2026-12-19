---
name: geo-figure-r
description: "Publication figures for the geosciences in R (ggplot2 + patchwork), with Python equivalents side by side - petrology and geochemistry diagrams (TAS, Harker, chondrite- and primitive-mantle-normalised REE and spider diagrams, AFM and other ternaries, isochrons with York regression, P-T paths), structural plots (rose diagrams), glaciology and geophysics time series. Producing a figure in R that ships - paper, report, export or kept artifact? Load this skill and source `scripts/geo_figure_style.R` - framed panels, inward ticks on four sides, grey annotations for interpretation, labelled reference lines with white halo, colour bars, and SVG/PDF/TIFF/PNG export. Uses the rules of `geo-figure-style` (data fidelity, label economy, colour, render-then-verify); for maps load `geo-maps`."
license: Apache-2.0
metadata:
  display-name: Geoscience figures in R
  adapted-from: figure-style (Claude Science bundled skill, Apache-2.0) - section layout; R visual language merged from the repository author's own petro-figure-r and nature-style-r skills; helper script written new
  verification: scripts/example_figure.R ran with R 4.6.1 and ggplot2 4.x on Windows on 2026-12-19 and rendered all eight panel types; york_fit recovered a synthetic 1200 Ma Rb-Sr isochron (1191 +/- 18 Ma 2 sigma, MSWD 1.02); normalise() and eu_anomaly() checked by hand. pyrolite equivalents (TAS template, normalize_to("Chondrite_MS95"), pyroplot.REE, ternary scatter) ran with pyrolite 0.3.10.
  third_party:
    - kind: software
      name: ggplot2 / patchwork / svglite / ragg
      license: MIT
      info_url: https://ggplot2.tidyverse.org
    - kind: software
      name: pyrolite
      license: MIT
      info_url: https://github.com/morganjwilliams/pyrolite
---


# Geoscience Figures in R

*A visual language and a set of diagram recipes for R. The correctness rules
(data fidelity, label economy, colour, render-then-verify) are those of
`geo-figure-style`; this skill adds the ggplot2 implementation and the
petrological and structural diagram types. Once loaded, run
`source("<this skill dir>/scripts/geo_figure_style.R")` before plotting.*

## §0 Scope

This skill is for **final-deliverable figures made in R**. Quick looks are drawn
plainly. Choose the language from the user's request or the existing pipeline
(an `.R` script to revise means R; a pandas/matplotlib pipeline means Python and
`geo-figure-style`); if neither is clear, ask once. Render every preview and
export with the chosen language; never cross-render in the other one. §1, §6 and
§9 are **correctness**; §2–§5 and §7 are **guidance** that a deliberate
alternative can override.

---

## §1 Before plotting

1. One-sentence claim per figure; each panel answers a distinct question. Drop
   panels that add nothing.
2. Plot from the rawest data available (per analysis, per crystal, per
   station), not from summary tables. Recompute any published numbers and tell
   the user about mismatches.
3. Uncertainty for every estimate:
   - proportions x/n: Wilson 95 % CI (`wilson()`), or the Jeffreys posterior
     Beta(x + ½, n − x + ½) when x = 0, n is small or draws are needed;
   - derived quantities (ratios, indices, thermobarometric estimates):
     propagate with Monte Carlo or bootstrap draws and report 2.5/97.5 %
     quantiles;
   - ages: 2σ with the decay constant and standard used; MSWD and n for
     isochrons and weighted means;
   - group comparisons: the test, the multiple-comparison correction and an
     effect size (Cliff's δ, ε², Cohen's d), not only P.
4. Interpretation is never drawn as data. Process fields, trajectories,
   tectonic-setting labels or depth/time axes not derived from the data appear
   only as grey annotations (`note()`, `note_arrow()`), worded descriptively, and
   are flagged in the caption.
5. Export a `*_source.csv` per panel.

---

## §2 Visual language

| Element | Rule |
|---|---|
| Frame | Full black box (`panel.border`, 0.45 mm); no separate axis lines |
| Ticks | Inward on all four sides, major 1.4 mm and minor 0.8 mm (`ticks_in()`) |
| Font | Arial/Helvetica; 7 pt body, 7.6 pt axis titles, 9 pt bold lowercase panel tags (a, b, c); sentence case |
| Marks | Shapes 21–25 with thin black outline (stroke 0.4–0.5), size ~2; shape = category (unit, paragenesis, lithology), fill = colour variable |
| Colour | Either categorical (fixed per sample or unit across ALL figures) or continuous (colour bar, perceptual palette: `pal_seq()` reversed magma, or cmcrameri via `scico`). One colour role per panel; no rainbow, no red/green-only contrast |
| Uncertainty | Thin black error bars (0.3–0.35), 2σ unless stated; translucent ribbons for curves and time series |
| Reference lines | Thin grey (0.35; key line 0.6 or dashed), labelled along the line, rotated to its slope (`line_angle()`), white halo (`halo_text()`) |
| Classification fields | Thin grey boundaries, italic grey field labels or codes, drawn beneath the data |
| Annotations | Grey (`grey55`) text with curved grey arrows; short and descriptive |
| Legends | Inside the panel in an empty corner, or direct labels; colour bar outside right, tall, framed, title rotated 90° |
| Bands | Very pale fills (grey 90–92 %) for units, periods or mineral-composition ranges; labels at the panel edge |
| Gridlines | None (ternary grids in very light grey) |
| Size | 89 mm (single column) or 183 mm (double column) wide; height up to ~170 mm |

---

## §3 Diagram types — R and Python side by side

| Question | Diagram | R (this skill) | Python |
|---|---|---|---|
| Volcanic rock classification | TAS (Le Bas et al. 1986) | `tas_base()` + points | `pyrolite.plot.templates.TAS()` |
| Fractionation / mixing trends | Harker diagrams (oxide vs SiO₂ or MgO) | scatter + `ticks_in()`, small multiples via patchwork | matplotlib / `df.pyroplot.scatter()` |
| REE patterns | Chondrite-normalised REE | `normalise(long, "CI_MS95")`, log y | `df.pyrochem.normalize_to("Chondrite_MS95", units="ppm").pyroplot.REE()` |
| Incompatible elements | Primitive-mantle spider diagram | `normalise(long, "PM_SM89")` with `SPIDER_ORDER` | `normalize_to("PM_SM89")` + `pyroplot.spider()` |
| Eu anomaly | Eu/Eu* | `eu_anomaly(ppm)` | compute from normalised Sm, Eu, Gd |
| Three components | AFM, feldspar, QAP, mineral end-members | `ternary_xy()` + `ternary_frame()` | `df[[a, b, c]].pyroplot.scatter()` (mpltern axes) |
| Isochron age | Rb–Sr, Sm–Nd, Lu–Hf, Pb–Pb | `york_fit()` with errors and correlation | IsoplotR (R) is the reference; in Python implement York (2004) the same way |
| Metamorphic evolution | P–T(–t) path | `geom_path(arrow =)` over pseudosection or thermobarometry points with error ellipses or bars | matplotlib `annotate`/`quiver` |
| Orientation populations | Rose diagram (strikes, bidirectional) | `geom_histogram()` + `coord_polar()` with mirrored data | `mplstereonet` rose or matplotlib polar bars |
| Poles and planes | Stereonet | prefer Python | `mplstereonet` (see `structural-geology`) |
| Change along a sequence | Stratigraphic / depth plot with bands | y = position, x = value with CI, `geom_path()` only where order is secure | matplotlib with inverted y |
| Glacier, GNSS or seismicity time series | Line + uncertainty ribbon | `geom_ribbon()` + `geom_line()` | matplotlib `fill_between` |
| Compositional profiles | Small multiples (rim–core profiles, transects) | facets, breaks at rejected points | matplotlib subplots |

Fields and normalising values are reproduced from the cited publications as
tabulated in pyrolite; name the version used in the caption (e.g. "CI chondrite
of McDonough & Sun 1995"). Classification boundaries that are not included —
for example the tholeiitic/calc-alkaline line of Irvine & Baragar (1971) on AFM
— are taken from the original table, never sketched by eye.

---

## §4 Style helper

`scripts/geo_figure_style.R` defines:

| Function | Purpose |
|---|---|
| `theme_geo()` | Framed panel, no grid, 7 pt text |
| `ticks_in()` | Inward major/minor ticks on four sides; also sets `coord_cartesian` limits (`xlog`/`ylog` for log axes) |
| `note()`, `note_arrow()` | Grey annotation text and curved arrows |
| `pal_seq()`, `colourbar_geo()` | Light-to-dark sequential palette and framed colour bar |
| `halo_text()`, `line_angle()` | Line labels with white halo, rotated to the drawn slope |
| `wilson()` | Wilson 95 % CI for proportions |
| `york_fit()` | York et al. (2004) regression: slope, intercept, 1σ errors, MSWD |
| `tas_fields()`, `tas_base()`, `TAS_CODES` | TAS polygons, boundaries and field codes |
| `NORM`, `REE`, `SPIDER_ORDER`, `normalise()`, `eu_anomaly()` | Normalisation to CI chondrite (MS95) and primitive mantle (SM89) |
| `ternary_xy()`, `ternary_frame()` | Ternary projection, frame and light grid |
| `save_pub()` | SVG + PDF + TIFF 600 dpi LZW + PNG preview at final size |

`scripts/example_figure.R` builds an eight-panel test figure from synthetic
data (TAS, Harker, REE, AFM ternary, isochron, P–T path, rose diagram, front
position time series); run it after any change to the helpers.

---

## §5 Pattern snippets

TAS with field codes beneath the data:
```r
ggplot(d, aes(SiO2, alk)) + tas_base() +
  geom_point(aes(fill = unit), shape = 21, size = 1.8, stroke = .4) +
  ticks_in(c(35, 80), c(0, 16), seq(40, 80, 10), seq(0, 16, 4), seq(35, 80, 5), seq(0, 16, 2), W = 60, H = 45) +
  theme_geo()
```
Spell out the codes (`TAS_CODES$field`) in the caption or a key.

Chondrite-normalised REE (long table: sample, element, ppm):
```r
nr <- normalise(long, "CI_MS95")
ggplot(nr, aes(element, norm, group = sample)) + geom_line(linewidth = .4) +
  geom_point(shape = 21, fill = "white", size = 1.5, stroke = .3) + scale_y_log10() +
  labs(x = NULL, y = "Sample / CI chondrite") + theme_geo() +
  theme(axis.ticks = element_line(linewidth = .4), axis.ticks.length = unit(-1, "mm"),
        axis.text.x = element_text(size = 5.5))
```

Ternary (apex a at top, b bottom left, c bottom right):
```r
xy <- ternary_xy(afm$F, afm$A, afm$M)
ggplot(xy, aes(tx, ty)) + ternary_frame(c("F", "A", "M")) + geom_point(shape = 21, fill = "grey70", size = 1.5)
```

Isochron with York regression:
```r
f <- york_fit(x, y, sx, sy, r)                       # 1-sigma inputs
age <- log(1 + f$slope) / lambda                     # state lambda and its source
ggplot(d, aes(x, y)) + geom_abline(intercept = f$intercept, slope = f$slope, colour = "grey40") +
  geom_errorbar(aes(ymin = y - 2*sy, ymax = y + 2*sy), width = 0, linewidth = .3) +
  geom_errorbar(aes(xmin = x - 2*sx, xmax = x + 2*sx), width = 0, linewidth = .3) +
  geom_point(shape = 21, fill = "white") + theme_geo()
```
Report age ± 2σ, MSWD and n; if MSWD is well above 1 for its n, say so and
expand the uncertainty or treat it as an errorchron. Use IsoplotR for final ages.

Reference lines labelled along the line (isopleths, ratios, thresholds):
```r
iso <- tibble(k = c(.5, 1, 2, 4)) |> mutate(xe = pmin(XMAX, YMAX / k), ye = k * xe,
  xt = c(50, 47, 44, 22), yt = k * xt, ang = line_angle(k, XL, YL, W, H))
geom_segment(data = iso, aes(0, 0, xend = xe, yend = ye), colour = "grey70", linewidth = .35, inherit.aes = FALSE) +
halo_text(iso, aes(x = xt, y = yt, label = paste0("k = ", k), angle = ang), ux = .55, uy = 1, colour = "grey50")
```

Rose diagram of strikes (mirror to make it bidirectional):
```r
rose <- tibble(az = c(strike, strike + 180) %% 360)
ggplot(rose, aes(az)) + geom_histogram(breaks = seq(0, 360, 10), fill = "grey60", colour = "black", linewidth = .2) +
  coord_polar(start = 0) + scale_x_continuous(breaks = seq(0, 315, 45), limits = c(0, 360)) + theme_geo()
```
State bin width and n; use equal-area (square-root) radial scaling when
comparing petal areas.

Sequence plot with bands (stratigraphy, cores, ice cores):
```r
geom_rect(data = bands, aes(xmin = -Inf, xmax = Inf, ymin = lo, ymax = hi), fill = bands$fill, inherit.aes = FALSE) +
geom_path(data = d |> filter(order_secure), colour = "grey35", linewidth = .4) +
geom_errorbar(aes(xmin = lo, xmax = hi), width = 0, linewidth = .35) + geom_point(aes(shape = group), size = 2.2)
```

---

## §6 Geoscience conventions

- Keep sample IDs exactly as in the source; if two spellings exist, choose one
  and give the mapping.
- Order samples stratigraphically or by age (oldest at the bottom or left);
  units with uncertain position go in a separate, labelled band and are not
  connected by lines.
- Shape encodes a geological group (unit, paragenesis, lithology); colour
  encodes sample or a continuous variable, consistently across all figures.
- Mineral composition ranges as pale bands with italic grey labels (e.g.
  plagioclase An30–50 andesine, An50–70 labradorite).
- Microprobe/EDS profiles: x = distance (µm) or point order (say which); break
  lines at rejected points, show them as × on the baseline and state the
  acceptance criteria (oxide totals, stoichiometry) in the caption. EDS is
  semiquantitative.
- Normalised diagrams name the normalising composition; ternaries name the
  components and whether they are wt% or mol%.
- Units written correctly (wt%, mol%, ppm, µm, MPa/GPa, °C, Ma); use the
  reader's decimal mark (`label_number(decimal.mark = ",")` for Portuguese and
  other languages that use a comma).
- Mineral abbreviations after Whitney & Evans (2010).

---

## §7 Delivery

SVG (editable text) + PDF + TIFF 600 dpi LZW + PNG preview at final size
(`save_pub()`); one script per figure plus the shared style file; tidy input
data; `*_source.csv` per panel; a README with draft captions stating n, centre,
spread or CI method, tests, corrections, normalising values and which overlays
are interpretation.

---

## §8 Gotchas

- Run R with `LANG=C.UTF-8` (or set the locale in the script) or accented text
  and symbols such as σ and ° break.
- Set limits in `coord_cartesian` (as `ticks_in()` does), not in
  `scale_*(limits =)`: scale limits silently drop error bars that cross the edge.
- ggplot2 ≥ 4.0 deprecates `geom_errorbarh()`: use `geom_errorbar()` with
  `xmin`/`xmax` and `width`.
- Keep `clip = "on"` so bars stay inside the frame; use `clip = "off"` only for
  deliberate outside labels with extra `plot.margin`.
- One legend position per plot: draw shape keys with `annotate()` when the
  colour bar sits outside.
- `geom_label()` ignores `angle`: use `halo_text()`; its offsets are in data
  units and need tuning per panel.
- Native pipe `|>` has no `.` placeholder; write small helpers instead.
  `formatC(digits =)` is not vectorised over digits.
- On Windows, "sans" maps to Arial; on Linux, install Arial or accept Liberation
  Sans and check the SVG font names.
- Classification-field labels in narrow fields collide: use field codes and a
  key rather than shrinking names until unreadable.

---

## §9 Render-then-verify

After every render, open the PNG preview at final size and check: no clipped or
overlapping text (field labels, line labels, legends, panel tags), error bars
inside the frame, ticks on all four sides, colour bar labelled with units,
fields and normalising values named, and every overlay that is interpretation
drawn in grey and flagged. Fix and re-render until clean; then export with
`save_pub()`.
