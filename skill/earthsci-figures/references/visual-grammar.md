# Visual Grammar & ggplot2 Engineering (`natsci-figures-r`)

## 1. Panel Anatomy
- **Boxed panels**: `panel.border = element_rect(fill = NA, colour = "black", linewidth = 0.45)` with `axis.line = element_blank()`.
- **Four-sided inward ticks**: use `ticks_in(xlim, ylim, xmaj, ymaj, xmin, ymin, W, H)` where `W` and `H` are approximate panel dimensions in mm so horizontal and vertical ticks have identical physical lengths (`1.4 mm` major, `0.8 mm` minor).
- **Faceted plots with free scales**: `ticks_in()` assumes a single coordinate box; for `facet_wrap(..., scales = "free")`, activate native inward ticks (`axis.ticks = element_line(linewidth = 0.35), axis.ticks.length = unit(-1.1, "mm")`).
- **Maps (`coord_sf`)**: never combine `ticks_in()` with `coord_sf()`. Use a crisp black frame, minimal graticule (or none), and a metric scale bar. Omit north arrows on polar stereographic maps.

## 2. Colour Architecture
| Role | Function | Rule |
|---|---|---|
| Categorical (≤ 7 classes) | `pal_okabe()` | Colourblind-safe Okabe–Ito palette; fix the mapping across ALL figures in a manuscript |
| Sequential magnitude | `pal_seq()` | Perceptually uniform (`rev(viridisLite::magma(...))` or `viridis`/`cividis`); light = low, dark = high |
| Diverging anomaly / residual | `pal_div()` / `scale_fill_anom()` | Centred strictly on zero (`RdBu` reversed or `cmocean` balance); symmetric limits; state clipped fraction when `oob = scales::squish` |
| Missing / masked cells | `na.value = "grey90"` | Visually distinct from zero and from background white |
| Interpretation / context | `"grey50"`–`"grey88"` | Never give interpretive arrows or event lines the same saturation as measured data |

## 3. Typography & Number Formatting
- Font: `Arial` / `Helvetica` (normalise `Liberation Sans` → `Arial` in SVG on Linux).
- Typographic minus: replace ASCII `-` with Unicode minus `\u2212` (`fmt_num()`).
- Negative exponents in SI: `m s⁻¹`, `kJ mol⁻¹`, `mol L⁻¹`, `W m⁻²`, `Gt yr⁻¹`.
- Locale awareness: decimal point `.` for English journals; decimal comma `,` (`decimal_mark = ","`) for Portuguese/European manuscripts.

## 4. Common ggplot2 Pitfalls & Fixes
1. **Never clip with `scale_*_continuous(limits = ...)`** when plotting error bars or ribbons — it silently drops out-of-range observations before computing geoms. Always set limits in `coord_cartesian(xlim = ..., ylim = ..., expand = FALSE)` (built into `ticks_in()`).
2. **`geom_label()` ignores `angle`**: use `halo_text()` for rotated labels along isolines, slopes, or contours. Tune `ux` and `uy` to ~0.5–1% of the respective axis spans.
3. **One legend position per ggplot**: when a colour bar sits outside right, place categorical shape/linetype keys inside an empty panel corner using `annotate("point", ...)` + `annotate("text", ...)`.
4. **Finite fill values**: satellite and instrument datasets often encode missing values as `-9999`, `3.4e38`, or `127`. Always convert known fill values to `NA` and log the count before plotting.
5. **UTF-8 on Windows/Linux**: set `Sys.setlocale("LC_ALL", ...)` or pass explicit Unicode escapes (`\u2212`, `\u00b1`, `\u00b0`, `\u03bc`, `\u207b\u00b9`) so symbols never break across OSes.
6. **Always inspect `*_preview.png` at 100% scale**: check overlaps, legend margins, halo offsets, and colour-bar readability before delivering.
