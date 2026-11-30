# ==============================================================================
# 05_hydrology_hydrogeology_data.R — Hydrology & Hydrogeology (Nature / Nature Water)
# Inspired by Jasechko et al. (2024, Nature) global aquifer trends:
# Multidecadal groundwater depth hydrographs contrasting accelerating depletion,
# moderate decline, and Managed Aquifer Recharge (MAR) recovery (a), regional
# aquifer trend distributions across climate zones with individual aquifers (b),
# and monthly catchment water budget P vs. ET, recharge & pumping (c).
# ==============================================================================

args <- commandArgs(trailingOnly = FALSE)
script_path <- sub("^--file=", "", args[grep("^--file=", args)])
ROOT <- if (length(script_path)) dirname(dirname(normalizePath(script_path))) else "."
source(file.path(ROOT, "R", "style_earthsci.R"))

set.seed(505)
OUT_DIR <- file.path(ROOT, "gallery")
SRC_DIR <- file.path(ROOT, "gallery", "source_data")
dir.create(SRC_DIR, showWarnings = FALSE, recursive = TRUE)

col_ok <- pal_okabe(4)

# ---- 1. Synthetic multidecadal monitoring-well hydrographs (1985-2025) ----
yr_w <- seq(1985, 2025, by = 0.5)
well_df <- bind_rows(
  tibble(
    year = yr_w,
    regime = "Accelerating decline (irrigated)",
    depth_m = 28 + 0.35 * (yr_w - 1985) + 0.022 * pmax(0, yr_w - 2003)^1.55 +
      1.1 * sin(2 * pi * yr_w) + rnorm(length(yr_w), 0, 0.7)
  ),
  tibble(
    year = yr_w,
    regime = "Moderate decline (urban)",
    depth_m = 20 + 0.24 * (yr_w - 1985) + 0.85 * sin(2 * pi * yr_w) + rnorm(length(yr_w), 0, 0.55)
  ),
  tibble(
    year = yr_w,
    regime = "Reversal & recovery (MAR 2008)",
    depth_m = ifelse(yr_w < 2008,
                     24 + 0.65 * (yr_w - 1985),
                     24 + 0.65 * (2008 - 1985) - 0.82 * (yr_w - 2008)) +
      0.95 * sin(2 * pi * yr_w) + rnorm(length(yr_w), 0, 0.6)
  )
)
write.csv(well_df, file.path(SRC_DIR, "fig05_hydrology_source_wells.csv"), row.names = FALSE)

# ---- 2. Synthetic aquifer-system trends across climate zones (m yr^-1; - = deepening) ----
aq_df <- bind_rows(
  tibble(zone = "Arid\n(n = 28)",      trend = rnorm(28, -0.58, 0.34)),
  tibble(zone = "Semi-arid\n(n = 32)", trend = rnorm(32, -0.32, 0.28)),
  tibble(zone = "Temperate\n(n = 26)", trend = rnorm(26, -0.06, 0.16)),
  tibble(zone = "Humid\n(n = 22)",     trend = rnorm(22,  0.04, 0.12))
) |>
  mutate(zone = factor(zone, levels = c("Arid\n(n = 28)", "Semi-arid\n(n = 32)",
                                        "Temperate\n(n = 26)", "Humid\n(n = 22)")))
aq_sum <- aq_df |>
  group_by(zone) |>
  summarise(med = median(trend), q25 = quantile(trend, 0.25), q75 = quantile(trend, 0.75), .groups = "drop")
write.csv(aq_df, file.path(SRC_DIR, "fig05_hydrology_source_aquifers.csv"), row.names = FALSE)

# ---- 3. Synthetic monthly catchment water budget (mm month^-1) ----
mo <- 1:12
bud_df <- tibble(
  month = mo,
  Precipitation = c(145, 132, 108, 62, 28, 12, 8, 11, 24, 65, 112, 138),
  ET            = c(72,  76,  82, 85, 78, 66, 62, 68, 76, 84, 80,  75),
  Pumping       = c(15,  18,  25, 42, 64, 78, 82, 76, 58, 36, 20,  16)
) |>
  mutate(Net_recharge = Precipitation - ET - Pumping)
write.csv(bud_df, file.path(SRC_DIR, "fig05_hydrology_source_budget.csv"), row.names = FALSE)

# ---- Panel a: Multidecadal monitoring-well depth hydrographs (deeper = downward) ----
pal_w <- c(
  "Accelerating decline (irrigated)" = col_ok[2],
  "Moderate decline (urban)"         = col_ok[1],
  "Reversal & recovery (MAR 2008)"   = col_ok[3]
)
p_a <- ggplot(well_df, aes(year, depth_m, colour = regime)) +
  geom_vline(xintercept = 2008, colour = col_ok[3], linetype = "32", linewidth = 0.45) +
  geom_line(linewidth = 0.65) +
  note(2008.8, 16.5, "MAR policy\nstart (2008)", hjust = 0, colour = col_ok[3], size = 1.85) +
  scale_colour_manual(values = pal_w, name = NULL) +
  scale_x_continuous(breaks = seq(1985, 2025, 10), labels = lab_minus(0)) +
  scale_y_reverse(breaks = seq(20, 60, 10), labels = lab_minus(0)) +
  labs(x = "Year", y = "Depth to water table (m b.g.s.)") +
  coord_cartesian(xlim = c(1984.5, 2025.8), ylim = c(64, 13), expand = FALSE) +
  theme_natsci_native_ticks() +
  theme(
    legend.position = c(0.03, 0.04),
    legend.justification = c(0, 0),
    legend.text = element_text(size = 5.3),
    legend.key.width = unit(4.5, "mm")
  )

# ---- Panel b: Aquifer trend distribution by climate zone (all replicates + median/IQR) ----
p_b <- ggplot(aq_df, aes(zone, trend)) +
  geom_hline(yintercept = 0, colour = "grey45", linewidth = 0.35, linetype = "22") +
  geom_jitter(width = 0.16, shape = 21, fill = "white", colour = col_ok[1], size = 1.35, stroke = 0.35, alpha = 0.8) +
  geom_errorbar(data = aq_sum, aes(y = med, ymin = q25, ymax = q75), width = 0.14, linewidth = 0.6, colour = "black") +
  geom_point(data = aq_sum, aes(y = med), shape = 21, fill = col_ok[2], colour = "black", size = 2.4, stroke = 0.45) +
  note(4.42, 0.36, "Rising (+)", hjust = 1, colour = col_ok[3], size = 1.8) +
  note(4.42, -1.22, "Depleting (\u2212)", hjust = 1, colour = col_ok[2], size = 1.8) +
  scale_y_continuous(breaks = seq(-1.2, 0.4, 0.4), labels = lab_minus(1)) +
  labs(x = NULL, y = "Groundwater trend (m yr\u207b\u00b9)") +
  coord_cartesian(xlim = c(0.45, 4.58), ylim = c(-1.35, 0.48), expand = FALSE) +
  theme_natsci_native_ticks() +
  theme(axis.text.x = element_text(size = 5.6))

# ---- Panel c: Monthly water budget (P, ET, pumping & recharge/deficit) ----
bud_long <- bud_df |>
  select(month, Precipitation, ET, Pumping) |>
  pivot_longer(-month, names_to = "term", values_to = "mm")
pal_b <- c("Precipitation" = col_ok[1], "ET" = col_ok[3], "Pumping" = col_ok[2])

p_c <- ggplot() +
  geom_col(data = bud_df, aes(month, Net_recharge, fill = Net_recharge > 0), width = 0.58, alpha = 0.35, show.legend = FALSE) +
  geom_hline(yintercept = 0, colour = "grey45", linewidth = 0.35) +
  geom_line(data = bud_long, aes(month, mm, colour = term), linewidth = 0.65) +
  geom_point(data = bud_long, aes(month, mm, colour = term, shape = term), size = 1.55) +
  note(7.0, -153, "Dry-season aquifer deficit", colour = col_ok[2], size = 1.8) +
  scale_fill_manual(values = c("TRUE" = col_ok[1], "FALSE" = col_ok[2])) +
  scale_colour_manual(values = pal_b, name = NULL) +
  scale_shape_manual(values = c(16, 15, 17), name = NULL) +
  scale_x_continuous(breaks = c(1, 4, 7, 10), labels = c("Jan", "Apr", "Jul", "Oct")) +
  scale_y_continuous(breaks = seq(-150, 150, 50), labels = lab_minus(0)) +
  labs(x = "Month", y = "Water flux (mm month\u207b\u00b9)") +
  ticks_in(c(0.4, 12.6), c(-168, 172), c(1, 4, 7, 10), seq(-150, 150, 50),
           1:12, seq(-150, 150, 25), W = 82, H = 46) +
  theme_natsci() +
  theme(
    legend.position = c(0.54, 0.97),
    legend.justification = c(0.5, 1),
    legend.direction = "horizontal",
    legend.text = element_text(size = 5.3),
    legend.key.width = unit(3.8, "mm")
  )

fig <- (p_a | (p_b / p_c)) + plot_layout(widths = c(1.06, 1.08)) +
  plot_annotation(tag_levels = "a")

save_natsci(fig, file.path(OUT_DIR, "fig05_hydrology_hydrogeology_data"), width_mm = 183, height_mm = 104)
