# ==============================================================================
# 02_sedimentology_stratigraphy_data.R — Integrated Stratigraphy (Nature Geoscience)
# Strictly rectangular (non-sloped) high-resolution 34-bed lithologic column
# with systems tracts, USGS vector patterns, U-Pb bentonites, MFS & scoured SB (a),
# depth-aligned d13C_org chemostratigraphy (b), TOC wt% (c), cumulative phi
# grain-size sorting curves (d), and fluvial palaeocurrent rose diagram (e).
# ==============================================================================

args <- commandArgs(trailingOnly = FALSE)
script_path <- sub("^--file=", "", args[grep("^--file=", args)])
ROOT <- if (length(script_path)) dirname(dirname(normalizePath(script_path))) else "."
source(file.path(ROOT, "R", "style_earthsci.R"))
source(file.path(ROOT, "R", "schematics_helpers.R"))

set.seed(703)
OUT_DIR <- file.path(ROOT, "gallery")
SRC_DIR <- file.path(ROOT, "gallery", "source_data")
dir.create(SRC_DIR, showWarnings = FALSE, recursive = TRUE)

col_ok <- pal_okabe(4)

# ---- 1. Strictly rectangular 34-bed stratigraphic log (0-30 m, ZERO sloped sides) ----
# Every bed has constant rectangular width (w_bot == w_top) stepping cleanly along Wentworth classes
bed_spec <- tribble(
  ~z0,  ~z1,  ~litho,            ~pattern,      ~w,   ~dot_sz, ~dot_step, ~scour,
  # 0 - 6.2 m: Carbonate-siliciclastic shelf (HST)
   0.0,  1.4, "Limestone",       "limestone",    2.2,  0.20,    0.30,      FALSE,
   1.4,  2.0, "Shale",           "shale",        0.9,  0.20,    0.30,      FALSE,
   2.0,  3.6, "Limestone",       "limestone",    2.2,  0.20,    0.30,      FALSE,
   3.6,  4.2, "Siltstone",       "siltstone",    1.7,  0.20,    0.30,      FALSE,
   4.2,  5.0, "Fine sandstone",  "sandstone",    3.3,  0.18,    0.28,      FALSE,
   5.0,  6.2, "Limestone",       "limestone",    2.2,  0.20,    0.30,      FALSE,
  # 6.2 - 8.6 m: Transgressive deepening (TST) + U-Pb bentonite #1 at 6.82 m
   6.2,  6.7, "Shale",           "shale",        0.9,  0.20,    0.30,      FALSE,
   6.7,  6.95,"Bentonite",       "coal",         1.1,  0.20,    0.30,      FALSE,
   6.95, 7.8, "Siltstone",       "siltstone",    1.7,  0.20,    0.30,      FALSE,
   7.8,  8.6, "Shale",           "shale",        0.9,  0.20,    0.30,      FALSE,
  # 8.6 - 12.8 m: Anoxic black-shale OAE / CIE interval (MFS at 11.0 m) + bentonite #2
   8.6, 10.1, "Black shale",     "black_shale",  0.9,  0.20,    0.30,      FALSE,
  10.1, 10.6, "Limestone",       "limestone",    2.0,  0.20,    0.30,      FALSE,
  10.6, 12.05,"Black shale",     "black_shale",  0.9,  0.20,    0.30,      FALSE,
  12.05,12.30,"Bentonite",       "coal",         1.1,  0.20,    0.30,      FALSE,
  12.30,12.8, "Black shale",     "black_shale",  0.9,  0.20,    0.30,      FALSE,
  # 12.8 - 22.0 m: Heterolithic prograding delta front -> mouth bar (HST)
  12.8, 13.7, "Shale",           "shale",        0.9,  0.20,    0.30,      FALSE,
  13.7, 14.3, "Siltstone",       "siltstone",    1.7,  0.20,    0.30,      FALSE,
  14.3, 14.8, "Shale",           "shale",        0.9,  0.20,    0.30,      FALSE,
  14.8, 15.6, "Fine sandstone",  "sandstone",    2.5,  0.17,    0.28,      FALSE,
  15.6, 16.1, "Siltstone",       "siltstone",    1.7,  0.20,    0.30,      FALSE,
  16.1, 17.0, "Fine sandstone",  "sandstone",    3.3,  0.18,    0.28,      FALSE,
  17.0, 17.5, "Siltstone",       "siltstone",    1.7,  0.20,    0.30,      FALSE,
  17.5, 18.8, "Fine sandstone",  "sandstone",    3.3,  0.20,    0.29,      FALSE,
  18.8, 19.3, "Siltstone",       "siltstone",    1.7,  0.20,    0.30,      FALSE,
  19.3, 20.6, "Medium sandstone","sandstone",    4.2,  0.23,    0.31,      FALSE,
  20.6, 22.0, "Medium sandstone","sandstone",    4.2,  0.25,    0.32,      FALSE,
  # 22.0 - 30.0 m: Scoured SB -> incised fluvial channel & floodplain (LST)
  22.0, 23.8, "Conglomerate",    "conglomerate", 6.0,  0.22,    0.32,      TRUE,
  23.8, 25.2, "Coarse sandstone","sandstone",    5.1,  0.29,    0.34,      FALSE,
  25.2, 26.5, "Medium sandstone","sandstone",    4.2,  0.24,    0.32,      FALSE,
  26.5, 27.6, "Fine sandstone",  "sandstone",    3.3,  0.19,    0.29,      FALSE,
  27.6, 28.15,"Coal",            "coal",         0.9,  0.20,    0.30,      FALSE,
  28.15,28.9, "Siltstone",       "siltstone",    1.7,  0.20,    0.30,      FALSE,
  28.9, 29.4, "Fine sandstone",  "sandstone",    2.5,  0.18,    0.28,      FALSE,
  29.4, 30.0, "Shale",           "shale",        0.9,  0.20,    0.30,      FALSE
) |>
  mutate(bed_id = row_number(), w_bot = w, w_top = w)

pal_lith <- c(
  "Limestone"        = "#CFE0EB",
  "Shale"            = "#D5DCE0",
  "Black shale"      = "#3F454C",
  "Siltstone"        = "#E6DFCB",
  "Fine sandstone"   = "#F6E7BE",
  "Medium sandstone" = "#EECF90",
  "Coarse sandstone" = "#E2AE6D",
  "Conglomerate"     = "#D28E66",
  "Bentonite"        = "#F0D34B",
  "Coal"             = "#232528"
)
write.csv(bed_spec, file.path(SRC_DIR, "fig02_sedimentology_source_log.csv"), row.names = FALSE)

bed_polys <- bind_rows(lapply(seq_len(nrow(bed_spec)), function(i) {
  b <- bed_spec[i, ]
  bed_polygon(b$z0, b$z1, b$w_bot, b$w_top, b$bed_id, scour_bot = b$scour, scour_amp = 0.25) |>
    mutate(litho = b$litho)
}))
orn <- litho_ornament_df(bed_spec, seed = 704)

struct_levels <- tribble(
  ~type,            ~cy,   ~h,
  "bivalve",         2.8,  0.85,
  "wave_ripple",     4.6,  0.85,
  "parallel_lam",    9.4,  0.90,
  "parallel_lam",   11.6,  0.90,
  "wave_ripple",    14.0,  0.85,
  "hcs",            16.6,  0.95,
  "hcs",            18.2,  0.95,
  "planar_xbed",    20.7,  1.05,
  "trough_xbed",    23.0,  1.00,
  "trough_xbed",    25.4,  1.05,
  "current_ripple", 27.1,  0.85,
  "rootlets",       28.8,  1.05
)
glyphs_df <- bind_rows(lapply(seq_len(nrow(struct_levels)), function(i) {
  sed_glyph_df(struct_levels$type[i], cx = 7.15, cy = struct_levels$cy[i],
               w = 0.96, h = struct_levels$h[i], gid = paste0("st", i))
}))

# ---- 2. Synthetic depth-aligned chemostratigraphy (d13C_org & TOC, n = 64) ----
set.seed(710)
z_chem <- sort(c(seq(0.3, 29.7, by = 0.48), 9.2, 10.8, 11.4, 12.1))
cie_shape <- 3.4 * exp(-((z_chem - 10.9)^2) / (2 * 1.55^2)) +
             0.75 * exp(-((z_chem - 13.8)^2) / (2 * 1.8^2))
d13c_val <- -27.2 + cie_shape + 0.25 * sin(z_chem * 0.45) + rnorm(length(z_chem), 0, 0.22)
toc_base <- 0.45 + 4.9 * exp(-((z_chem - 10.8)^2) / (2 * 1.15^2)) *
            ifelse(z_chem >= 8.3 & z_chem <= 13.2, 1.0, 0.25) +
            1.8 * exp(-((z_chem - 27.9)^2) / (2 * 0.35^2))
toc_val  <- pmax(0.12, toc_base + rnorm(length(z_chem), 0, 0.18))

chem_df <- tibble(
  height_m  = z_chem,
  d13C_org  = d13c_val,
  d13C_sm   = as.numeric(stats::filter(d13c_val, c(0.25, 0.5, 0.25), sides = 2)),
  TOC_wt    = toc_val
) |>
  mutate(d13C_sm = ifelse(is.na(d13C_sm), d13C_org, d13C_sm))
write.csv(chem_df, file.path(SRC_DIR, "fig02_sedimentology_source_chemostrat.csv"), row.names = FALSE)

# ---- 3. Synthetic cumulative grain-size curves (phi scale) ----
phi_grid <- seq(-2.5, 7.5, by = 0.25)
gs_df <- bind_rows(
  tibble(env = "Mouth bar (well sorted)",  phi = phi_grid,
         cum_pct = 100 * pnorm(phi_grid, mean = 2.1, sd = 0.48)),
  tibble(env = "Fluvial ch. (mod. sorted)", phi = phi_grid,
         cum_pct = 100 * pnorm(phi_grid, mean = 1.3, sd = 1.05)),
  tibble(env = "Debris flow (poorly)",     phi = phi_grid,
         cum_pct = 100 * pnorm(phi_grid, mean = 0.8, sd = 2.40))
) |>
  mutate(is_pt = (seq_along(phi) %% 3 == 1))
write.csv(gs_df, file.path(SRC_DIR, "fig02_sedimentology_source_grainsize.csv"), row.names = FALSE)

# ---- 4. Synthetic fluvial palaeocurrents (n = 85) ----
set.seed(703)
n_pc <- 85
az_deg <- (rnorm(n_pc, 68, 26)) %% 360
az_rad <- az_deg * pi / 180
C_bar <- mean(cos(az_rad)); S_bar <- mean(sin(az_rad))
mean_az <- (atan2(S_bar, C_bar) * 180 / pi) %% 360
R_bar <- sqrt(C_bar^2 + S_bar^2)
rose_bins <- tibble(az = az_deg) |> mutate(bin = floor(az / 20) * 20 + 10) |> count(bin, name = "freq")
max_freq <- max(rose_bins$freq)
write.csv(tibble(azimuth_deg = az_deg), file.path(SRC_DIR, "fig02_sedimentology_source_palaeocurrent.csv"), row.names = FALSE)

# ---- Panel a: Strictly rectangular lithostratigraphic column ----
wentworth_x   <- c(0.9, 1.7, 2.5, 3.3, 4.2, 5.1, 6.0)
wentworth_lab <- c("M", "Si", "Vf", "F", "M", "C", "G")
st_df <- tibble(
  z0 = c(0.0, 6.2, 12.8, 22.0), z1 = c(6.2, 12.8, 22.0, 30.0), zm = c(3.1, 9.5, 17.4, 26.0),
  lab = c("HST", "TST", "HST", "LST"), fill = c("#E8EEF2", "#D6E6F2", "#E8EEF2", "#F5E4D6")
)
sb_xs <- seq(0, 6.05, length.out = 28)
sb_df <- tibble(x = sb_xs, z = 22.0 - 0.25 * abs(sin(pi * sb_xs / (6.0 / 3.5))))

p_a <- ggplot() +
  annotate("rect", xmin = 0, xmax = 8.1, ymin = 8.6, ymax = 12.8, fill = "#F5EFE2", alpha = 0.85) +
  geom_rect(data = st_df, aes(xmin = -1.35, xmax = 0, ymin = z0, ymax = z1),
            fill = st_df$fill, colour = "grey55", linewidth = 0.28) +
  geom_text(data = st_df, aes(x = -0.68, y = zm, label = lab),
            angle = 90, size = 1.9, family = FONT, fontface = "bold", colour = "grey25") +
  annotate("segment", x = wentworth_x, xend = wentworth_x, y = 0, yend = 30, colour = "grey90", linewidth = 0.22) +
  annotate("segment", x = 6.30, xend = 6.30, y = 0, yend = 32.1, colour = "grey55", linewidth = 0.35) +
  annotate("rect", xmin = -1.35, xmax = 8.1, ymin = 30.0, ymax = 32.1, fill = "#F3F3F1", colour = NA) +
  annotate("segment", x = -1.35, xend = 8.1, y = 30.0, yend = 30.0, colour = "grey25", linewidth = 0.38) +
  note(-0.68, 31.05, "ST", colour = "black", size = 1.8, fontface = "bold") +
  note(3.15, 31.05, "Lithology & grain size", colour = "black", size = 1.85, fontface = "bold") +
  note(7.20, 31.05, "Str.", colour = "black", size = 1.8, fontface = "bold") +
  geom_polygon(data = bed_polys, aes(x, z, group = bed_id, fill = litho), colour = "grey20", linewidth = 0.26) +
  geom_segment(data = orn$segs, aes(x = x, xend = xend, y = z, yend = zend), colour = "grey30", linewidth = 0.18) +
  geom_segment(data = orn$segs_light, aes(x = x, xend = xend, y = z, yend = zend), colour = "grey78", linewidth = 0.17) +
  geom_point(data = orn$pts, aes(x, z, size = sz), colour = "grey28", shape = 16, show.legend = FALSE) +
  scale_size_identity() +
  geom_polygon(data = orn$pebbles, aes(x, z, group = pid), fill = "#F0E6D8", colour = "grey25", linewidth = 0.20) +
  annotate("segment", x = 0, xend = 8.1, y = 11.0, yend = 11.0, colour = col_ok[1], linetype = "32", linewidth = 0.5) +
  geom_path(data = sb_df, aes(x, z), colour = col_ok[2], linewidth = 0.78) +
  annotate("segment", x = 6.05, xend = 8.1, y = 22.0, yend = 22.0, colour = col_ok[2], linetype = "22", linewidth = 0.45) +
  annotate("point", x = c(1.50, 1.50), y = c(6.82, 12.18), shape = 24, size = 1.65, fill = "#F0D34B", colour = "black", stroke = 0.35) +
  note(1.95,  6.82, "94.42 \u00b1 0.04 Ma", hjust = 0, colour = "grey20", size = 1.62) +
  note(1.95, 12.18, "93.88 \u00b1 0.03 Ma", hjust = 0, colour = "grey20", size = 1.62) +
  geom_path(data = glyphs_df, aes(x, y, group = grp), colour = "grey18", linewidth = 0.30) +
  scale_fill_manual(values = pal_lith, guide = "none") +
  scale_x_continuous(breaks = wentworth_x, labels = wentworth_lab) +
  scale_y_continuous(breaks = seq(0, 30, 5), labels = lab_minus(0)) +
  labs(x = "Wentworth grain size", y = "Stratigraphic height (m)", tag = "a") +
  coord_cartesian(xlim = c(-1.35, 8.1), ylim = c(0, 32.1), expand = FALSE) +
  theme_natsci_native_ticks() +
  theme(axis.text.x = element_text(size = 5.4), plot.margin = margin(3, 1.5, 1, 3))

# ---- Panel b: d13C_org chemostratigraphy ----
p_b <- ggplot(chem_df, aes(d13C_org, height_m)) +
  annotate("rect", xmin = -Inf, xmax = Inf, ymin = 8.6, ymax = 12.8, fill = "#F5EFE2", alpha = 0.85) +
  annotate("rect", xmin = -Inf, xmax = Inf, ymin = 30.0, ymax = 32.1, fill = "#F3F3F1", colour = NA) +
  annotate("segment", x = -Inf, xend = Inf, y = 30.0, yend = 30.0, colour = "grey25", linewidth = 0.38) +
  annotate("text", x = -25.4, y = 31.05, label = "bold(delta^13*C[org]~'(\u2030)')", parse = TRUE,
           size = 1.85, family = FONT, colour = "black") +
  annotate("segment", x = -Inf, xend = Inf, y = 11.0, yend = 11.0, colour = col_ok[1], linetype = "32", linewidth = 0.45) +
  annotate("segment", x = -Inf, xend = Inf, y = 22.0, yend = 22.0, colour = col_ok[2], linetype = "22", linewidth = 0.45) +
  geom_path(aes(x = d13C_sm), colour = col_ok[1], linewidth = 0.65) +
  geom_point(shape = 21, fill = "white", colour = col_ok[1], size = 1.15, stroke = 0.35) +
  note(-22.8, 9.6, "CIE\n+3.4\u2030", hjust = 1, colour = "#8C4A0E", size = 1.75, fontface = "bold") +
  note(-22.8, 22.8, "SB", hjust = 1, colour = col_ok[2], size = 1.8, fontface = "bold") +
  scale_x_continuous(breaks = c(-28, -26, -24), labels = lab_minus(0)) +
  scale_y_continuous(breaks = seq(0, 30, 5), labels = NULL) +
  labs(x = expression(delta^{13}*C[org]~'(\u2030 VPDB)'), y = NULL, tag = "b") +
  coord_cartesian(xlim = c(-28.2, -22.5), ylim = c(0, 32.1), expand = FALSE) +
  theme_natsci_native_ticks() +
  theme(axis.text.y = element_blank(), axis.text.x = element_text(size = 5.4), plot.margin = margin(3, 1.5, 1, 1))

# ---- Panel c: TOC (wt%) ----
p_c <- ggplot(chem_df, aes(TOC_wt, height_m)) +
  annotate("rect", xmin = -Inf, xmax = Inf, ymin = 8.6, ymax = 12.8, fill = "#F5EFE2", alpha = 0.85) +
  annotate("rect", xmin = -Inf, xmax = Inf, ymin = 30.0, ymax = 32.1, fill = "#F3F3F1", colour = NA) +
  annotate("segment", x = -Inf, xend = Inf, y = 30.0, yend = 30.0, colour = "grey25", linewidth = 0.38) +
  note(3.3, 31.05, "TOC (wt%)", colour = "black", size = 1.85, fontface = "bold") +
  annotate("segment", x = -Inf, xend = Inf, y = 11.0, yend = 11.0, colour = col_ok[1], linetype = "32", linewidth = 0.45) +
  annotate("segment", x = -Inf, xend = Inf, y = 22.0, yend = 22.0, colour = col_ok[2], linetype = "22", linewidth = 0.45) +
  geom_ribbon(aes(xmin = 0, xmax = TOC_wt), fill = alpha("grey35", 0.25), colour = NA, orientation = "y") +
  geom_path(colour = "grey20", linewidth = 0.55) +
  geom_point(shape = 21, fill = "grey25", colour = "white", size = 1.15, stroke = 0.25) +
  note(6.25, 12.15, "MFS", hjust = 1, colour = col_ok[1], size = 1.8, fontface = "bold") +
  note(6.25, 9.15, "Anoxic\nOAE", hjust = 1, colour = "#7A4512", size = 1.7) +
  note(6.25, 27.9, "Coal", hjust = 1, colour = "grey25", size = 1.7) +
  scale_x_continuous(breaks = c(0, 2, 4, 6), labels = lab_minus(0)) +
  scale_y_continuous(breaks = seq(0, 30, 5), labels = NULL) +
  labs(x = "TOC (wt%)", y = NULL, tag = "c") +
  coord_cartesian(xlim = c(0, 6.5), ylim = c(0, 32.1), expand = FALSE) +
  theme_natsci_native_ticks() +
  theme(axis.text.y = element_blank(), axis.text.x = element_text(size = 5.4), plot.margin = margin(3, 3, 1, 1))

# ---- Unified vector symbol key ----
lit_key <- tibble(
  x0   = seq(0.45, 22.65, length.out = 7),
  lab  = c("Limestone", "Shale", "Black shale", "Siltstone", "Sandstone", "Conglom.", "Coal / ash"),
  fill = c("#CFE0EB", "#D5DCE0", "#3F454C", "#E6DFCB", "#EECF90", "#D28E66", "#232528")
)
str_key <- tibble(
  type = c("parallel_lam", "wave_ripple", "current_ripple", "hcs",
           "planar_xbed", "trough_xbed", "rootlets", "bivalve"),
  lab  = c("Parallel", "Wave rip.", "Curr. rip.", "HCS",
           "Planar xb.", "Trough xb.", "Rootlets", "Bivalve"),
  cx   = c(0.80, 3.85, 7.20, 10.45, 12.85, 16.50, 20.30, 23.55)
)
str_key_glyphs <- bind_rows(lapply(seq_len(nrow(str_key)), function(i) {
  sed_glyph_df(str_key$type[i], cx = str_key$cx[i], cy = 0.55, w = 0.72, h = 0.55, gid = paste0("sk", i))
}))
p_key <- ggplot() +
  geom_rect(data = lit_key, aes(xmin = x0, xmax = x0 + 0.85, ymin = 1.38, ymax = 1.98),
            fill = lit_key$fill, colour = "grey20", linewidth = 0.28) +
  annotate("rect", xmin = lit_key$x0[7] + 0.43, xmax = lit_key$x0[7] + 0.85, ymin = 1.38, ymax = 1.98,
           fill = "#F0D34B", colour = "grey20", linewidth = 0.25) +
  geom_text(data = lit_key, aes(x = x0 + 1.05, y = 1.68, label = lab), hjust = 0, size = 1.72, family = FONT, colour = "grey15") +
  geom_path(data = str_key_glyphs, aes(x, y, group = grp), colour = "grey15", linewidth = 0.30) +
  geom_text(data = str_key, aes(x = cx + 0.48, y = 0.55, label = lab), hjust = 0, size = 1.66, family = FONT, colour = "grey20") +
  coord_cartesian(xlim = c(0, 26.2), ylim = c(0.0, 2.25), expand = FALSE) +
  theme_schematic(framed = TRUE) +
  theme(panel.border = element_rect(fill = NA, colour = "grey72", linewidth = 0.3), plot.margin = margin(1, 3, 2, 3))

# ---- Panel d: Grain-size curves ----
pal_env <- c("Mouth bar (well sorted)" = col_ok[1], "Fluvial ch. (mod. sorted)" = col_ok[2], "Debris flow (poorly)" = col_ok[3])
p_d <- ggplot(gs_df, aes(phi, cum_pct)) +
  geom_hline(yintercept = 50, colour = "grey78", linetype = "22", linewidth = 0.35) +
  geom_line(aes(colour = env), linewidth = 0.65) +
  geom_point(data = filter(gs_df, is_pt), aes(fill = env, shape = env), size = 1.45, stroke = 0.32) +
  note(7.2, 56.0, "Median (D\u2085\u2080)", hjust = 1, colour = "grey45", size = 1.85) +
  note(-2.35, 95.0, "Coarser \u2190  \u2192 Finer", hjust = 0, colour = "grey45", size = 1.85) +
  scale_colour_manual(values = pal_env, guide = "none") +
  scale_fill_manual(values = pal_env, name = NULL) +
  scale_shape_manual(values = c(21, 22, 24), name = NULL) +
  scale_x_continuous(breaks = seq(-2, 6, 2), labels = lab_minus(0)) +
  scale_y_continuous(breaks = seq(0, 100, 25), labels = lab_minus(0)) +
  labs(x = "Grain size (\u03c6 = \u2212log\u2082 d)", y = "Cumulative wt (%)", tag = "d") +
  ticks_in(c(-2.6, 7.6), c(-3, 105), seq(-2, 6, 2), seq(0, 100, 25),
           seq(-2, 7, 1), seq(0, 100, 12.5), W = 54, H = 48) +
  theme_natsci() +
  theme(legend.position = c(0.99, 0.02), legend.justification = c(1, 0),
        legend.text = element_text(size = 4.9), legend.key.size = unit(2.2, "mm"), legend.margin = margin(1, 1, 1, 1))

# ---- Panel e: Palaeocurrent rose ----
p_e <- ggplot(rose_bins, aes(x = bin, y = freq)) +
  geom_col(width = 19, fill = alpha(col_ok[1], 0.72), colour = "black", linewidth = 0.28) +
  annotate("segment", x = mean_az, xend = mean_az, y = 0, yend = max_freq * 1.08,
           colour = col_ok[2], linewidth = 0.75,
           arrow = arrow(length = unit(1.5, "mm"), type = "closed", angle = 22)) +
  scale_x_continuous(limits = c(0, 360), breaks = c(0, 90, 180, 270), labels = c("N", "E", "S", "W")) +
  scale_y_continuous(limits = c(0, max_freq * 1.25), breaks = c(10, 20)) +
  coord_polar(start = 0) +
  labs(title = sprintf("Fluvial palaeocurrents\nn = %d, Mean = %.0f\u00b0, R = %.2f", n_pc, mean_az, R_bar),
       x = NULL, y = NULL, tag = "e") +
  theme_minimal(base_size = FS, base_family = FONT) +
  theme(
    plot.title = element_text(size = FS - 0.5, hjust = 0.5, colour = "grey20", margin = margin(b = 2)),
    panel.grid.major = element_line(colour = "grey85", linewidth = 0.28), panel.grid.minor = element_blank(),
    axis.text.y = element_blank(), axis.text.x = element_text(size = FS - 0.2, colour = "black", face = "bold"),
    panel.border = element_rect(fill = NA, colour = "black", linewidth = LW_FRAME),
    plot.tag = element_text(size = 9.5, face = "bold"), plot.margin = margin(3, 3, 2, 3)
  )

left_tracks <- (p_a | p_b | p_c) + plot_layout(widths = c(1.55, 0.92, 0.78))
left_block  <- (left_tracks / p_key) + plot_layout(heights = c(1.0, 0.14))
right_block <- (p_d / p_e) + plot_layout(heights = c(1.0, 1.05))
fig <- (left_block | right_block) + plot_layout(widths = c(1.92, 1.0))

save_natsci(fig, file.path(OUT_DIR, "fig02_sedimentology_stratigraphy_data"), width_mm = 183, height_mm = 124)
