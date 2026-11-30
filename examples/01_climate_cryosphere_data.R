# ==============================================================================
# 01_climate_cryosphere_data.R — Climate & Cryosphere Quantitative Figure (R)
# Spatial dh/dt thinning field with BH-FDR field significance & masked ocean (a),
# autocorrelated monthly elevation-anomaly series with AR(1) n_eff CI (b), and
# seasonal climatology envelope (10th-90th percentile) vs. extreme warm year (c).
# ==============================================================================

args <- commandArgs(trailingOnly = FALSE)
script_path <- sub("^--file=", "", args[grep("^--file=", args)])
ROOT <- if (length(script_path)) dirname(dirname(normalizePath(script_path))) else "."
source(file.path(ROOT, "R", "style_earthsci.R"))

set.seed(104)
OUT_DIR <- file.path(ROOT, "gallery")
SRC_DIR <- file.path(ROOT, "gallery", "source_data")
dir.create(SRC_DIR, showWarnings = FALSE, recursive = TRUE)

col_ok <- pal_okabe(4)

# ---- 1. Synthetic spatial elevation-change rate (dh/dt) + BH-FDR significance ----
grid_geo <- expand_grid(x_km = seq(0, 120, by = 4), y_km = seq(0, 80, by = 4)) |>
  mutate(
    is_ocean = (x_km < 22 + 6 * sin(y_km / 18)),
    true_dhdt = ifelse(
      is_ocean, NA_real_,
      -1.45 * exp(-((x_km - 36)^2) / (2 * 24^2) - ((y_km - 42)^2) / (2 * 26^2)) +
        0.18 * exp(-((x_km - 102)^2) / (2 * 22^2))
    ),
    se_dhdt = ifelse(is_ocean, NA_real_, 0.24),
    dhdt    = ifelse(is_ocean, NA_real_, true_dhdt + rnorm(n(), 0, 0.24)),
    p_val   = ifelse(is_ocean, NA_real_, 2 * pnorm(-abs(dhdt / 0.24)))
  )
valid_idx <- which(!grid_geo$is_ocean)
grid_geo$sig_fdr <- FALSE
grid_geo$sig_fdr[valid_idx] <- fdr_mask(grid_geo$p_val[valid_idx], alpha_fdr = 0.10)
write.csv(grid_geo, file.path(SRC_DIR, "fig01_climate_source_field.csv"), row.names = FALSE)

# ---- 2. Synthetic autocorrelated monthly anomaly series (1995-2025) ----
t_yr <- seq(1995, 2025 + 11 / 12, by = 1 / 12)
n_m  <- length(t_yr)
eps  <- numeric(n_m); phi_ar <- 0.72
for (i in 2:n_m) eps[i] <- phi_ar * eps[i - 1] + rnorm(1, 0, 0.22)
anom <- -0.068 * (t_yr - 2005) + 0.16 * sin(2 * pi * t_yr) + eps
base_mean <- mean(anom[t_yr >= 1995 & t_yr < 2015])
ts_df <- tibble(
  year_dec = t_yr,
  year     = floor(t_yr),
  month    = round((t_yr - floor(t_yr)) * 12) + 1,
  anom_m   = anom - base_mean,
  se_m     = 0.14
)
ann_df <- ts_df |>
  group_by(year) |>
  summarise(year_dec = mean(year_dec), anom_m = mean(anom_m), .groups = "drop")
tr <- trend_neff(ts_df$year_dec, ts_df$anom_m)
ci_half <- 0.5 * (tr$hi - tr$lo)
trend_line <- tibble(
  year_dec = seq(min(t_yr), max(t_yr), length.out = 100),
  fit      = tr$intercept + tr$slope * year_dec,
  se_band  = ci_half * abs(year_dec - mean(t_yr))
)
write.csv(ts_df, file.path(SRC_DIR, "fig01_climate_source_timeseries.csv"), row.names = FALSE)

# ---- 3. Seasonal climatology envelope (1995-2020) vs. 2025 extreme year ----
clim_df <- ts_df |>
  filter(year <= 2020) |>
  group_by(month) |>
  summarise(
    med = median(anom_m),
    q10 = quantile(anom_m, 0.10),
    q90 = quantile(anom_m, 0.90),
    .groups = "drop"
  )
yr2025_df <- ts_df |> filter(year == 2025)

# ---- Panel a: Spatial dh/dt field with BH-FDR stippling ----
p_a <- ggplot(grid_geo, aes(x_km, y_km)) +
  geom_tile(aes(fill = dhdt)) +
  geom_tile(data = filter(grid_geo, is_ocean), fill = "grey88", colour = NA) +
  geom_point(data = filter(grid_geo, sig_fdr), shape = 16, size = 0.50, colour = "black", alpha = 0.72) +
  note(10.5, 42, "Ocean\n(masked)", colour = "grey35", size = 1.85, angle = 90) +
  note(116, 74, "Dots: BH-FDR\n(\u03b1 = 0.10)", hjust = 1, vjust = 1, colour = "black", size = 1.85) +
  scale_fill_gradientn(colours = pal_div(256), limits = c(-1.8, 1.8), oob = squish, na.value = "grey88",
                       guide = colourbar_nat("dh/dt (m yr\u207b\u00b9)", height_mm = 42)) +
  scale_x_continuous(breaks = seq(0, 120, 40), labels = lab_minus(0)) +
  scale_y_continuous(breaks = seq(0, 80, 20), labels = lab_minus(0)) +
  labs(x = "Distance inland (km)", y = "Along-coast distance (km)") +
  coord_fixed(xlim = c(0, 120), ylim = c(0, 80), expand = FALSE) +
  theme_natsci_native_ticks() +
  theme(legend.position = "right")

# ---- Panel b: Autocorrelated anomaly time series with AR(1) n_eff CI ----
p_b <- ggplot(ts_df, aes(year_dec, anom_m)) +
  geom_hline(yintercept = 0, colour = "grey75", linewidth = 0.35, linetype = "22") +
  geom_vline(xintercept = 2015.5, colour = "grey55", linewidth = 0.35, linetype = "33") +
  geom_ribbon(aes(ymin = anom_m - se_m, ymax = anom_m + se_m), fill = "grey82", alpha = 0.75) +
  geom_line(colour = "grey45", linewidth = 0.32) +
  geom_ribbon(data = trend_line, aes(x = year_dec, ymin = fit - se_band, ymax = fit + se_band),
              fill = col_ok[2], alpha = 0.20, inherit.aes = FALSE) +
  geom_line(data = trend_line, aes(x = year_dec, y = fit), colour = col_ok[2], linewidth = 0.70, inherit.aes = FALSE) +
  geom_point(data = ann_df, shape = 21, fill = "white", colour = col_ok[1], size = 1.55, stroke = 0.4) +
  note(2016.2, 1.48, "Warm-inflow\nregime", hjust = 0, colour = "grey42", size = 1.85) +
  note(1996.0, -2.25,
       sprintf("Trend: %.3f \u00b1 %.3f m yr\u207b\u00b9 (95%% CI)\nAR(1) r\u2081 = %.2f, n_eff = %.0f (n = %d)",
               tr$slope, ci_half, tr$r1, tr$n_eff, tr$n),
       hjust = 0, colour = col_ok[2], size = 1.85) +
  scale_x_continuous(breaks = seq(1995, 2025, 5), labels = lab_minus(0)) +
  scale_y_continuous(breaks = seq(-2, 2, 1), labels = lab_minus(0)) +
  labs(x = "Year", y = "Elevation anomaly (m)") +
  ticks_in(c(1994.5, 2026.3), c(-2.75, 1.85), seq(1995, 2025, 5), seq(-2, 1, 1),
           seq(1995, 2025, 2.5), seq(-2.5, 1.5, 0.5), W = 96, H = 48) +
  theme_natsci()

# ---- Panel c: Seasonal climatology (10-90th pct) vs. 2025 ----
p_c <- ggplot(clim_df, aes(month)) +
  geom_hline(yintercept = 0, colour = "grey78", linewidth = 0.3, linetype = "22") +
  geom_ribbon(aes(ymin = q10, ymax = q90), fill = alpha(col_ok[1], 0.22)) +
  geom_line(aes(y = med), colour = col_ok[1], linewidth = 0.65) +
  geom_line(data = yr2025_df, aes(month, anom_m), colour = col_ok[2], linewidth = 0.70) +
  geom_point(data = yr2025_df, aes(month, anom_m), shape = 21, fill = col_ok[2], colour = "black", size = 1.5, stroke = 0.35) +
  note(1.4, 0.92, "1995\u20132020 median\n& 10\u201390th pct.", hjust = 0, colour = col_ok[1], size = 1.85) +
  note(1.4, -2.05, "2025 extreme", hjust = 0, colour = col_ok[2], size = 1.85, fontface = "bold") +
  scale_x_continuous(breaks = c(1, 4, 7, 10), labels = c("Jan", "Apr", "Jul", "Oct")) +
  scale_y_continuous(breaks = seq(-2, 1, 1), labels = lab_minus(0)) +
  labs(x = "Month", y = "Elevation anomaly (m)") +
  ticks_in(c(0.6, 12.4), c(-2.45, 1.25), c(1, 4, 7, 10), seq(-2, 1, 1),
           1:12, seq(-2, 1, 0.5), W = 62, H = 48) +
  theme_natsci()

fig <- (p_a | (p_b / p_c)) + plot_layout(widths = c(1.02, 1.08)) +
  plot_annotation(tag_levels = "a")

save_natsci(fig, file.path(OUT_DIR, "fig01_climate_cryosphere_data"), width_mm = 183, height_mm = 104)
