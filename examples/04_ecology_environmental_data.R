# ==============================================================================
# 04_ecology_environmental_data.R — Ecology & Environmental Science (Nature style)
# Inspired by Gatti et al. (2021, Nature) Amazonia carbon balance:
# Regional carbon flux decomposition (FC_total, FC_fire, NBE) with individual
# annual replicates + 95% CI (a), 2010-2024 annual NBE trajectories across
# intact vs. deforested sectors highlighting extreme droughts (b), and dry-season
# flux response to temperature anomaly & deforestation fraction (c).
# ==============================================================================

args <- commandArgs(trailingOnly = FALSE)
script_path <- sub("^--file=", "", args[grep("^--file=", args)])
ROOT <- if (length(script_path)) dirname(dirname(normalizePath(script_path))) else "."
source(file.path(ROOT, "R", "style_earthsci.R"))

set.seed(404)
OUT_DIR <- file.path(ROOT, "gallery")
SRC_DIR <- file.path(ROOT, "gallery", "source_data")
dir.create(SRC_DIR, showWarnings = FALSE, recursive = TRUE)

col_ok <- pal_okabe(4)

# ---- 1. Synthetic annual carbon fluxes (2010-2024, g C m^-2 yr^-1; + = source) ----
years <- 2010:2024
n_y   <- length(years)
# Extreme El Nino drought pulses in 2015-2016 and 2023-2024
drought_idx <- ifelse(years %in% c(2015, 2016, 2023, 2024), 1.0, 0.0)

sim_sector <- function(sector, nbe_base, nbe_trend, fire_base, fire_drought, defor_pct) {
  fire_flux <- pmax(2, fire_base + fire_drought * drought_idx + rnorm(n_y, 0, 12))
  nbe_flux  <- nbe_base + nbe_trend * (years - 2010) + (38 + 25 * (defor_pct / 30)) * drought_idx + rnorm(n_y, 0, 18)
  tibble(
    year = years,
    sector = sector,
    defor_pct = defor_pct + seq(0, 6, length.out = n_y) + rnorm(n_y, 0, 1.2),
    T_anom_C = 0.06 * (years - 2010) + 0.85 * drought_idx + rnorm(n_y, 0, 0.22),
    FC_fire = fire_flux,
    NBE = nbe_flux,
    FC_total = nbe_flux + fire_flux
  )
}

eco_df <- bind_rows(
  sim_sector("Intact West (<10% defor.)",       nbe_base = -58, nbe_trend =  1.8, fire_base = 18, fire_drought = 18, defor_pct = 6),
  sim_sector("Deforested SE (>30% defor.)",     nbe_base =  22, nbe_trend =  5.4, fire_base = 64, fire_drought = 55, defor_pct = 32)
)
write.csv(eco_df, file.path(SRC_DIR, "fig04_ecology_source_fluxes.csv"), row.names = FALSE)

# Long format for panel a (flux decomposition)
flux_long <- eco_df |>
  pivot_longer(cols = c(FC_total, FC_fire, NBE), names_to = "component", values_to = "flux") |>
  mutate(
    component = factor(component, levels = c("FC_total", "FC_fire", "NBE"),
                       labels = c("Total flux\n(FC_tot)", "Fire\n(FC_fire)", "Net biome\n(NBE)"))
  )
flux_sum <- flux_long |>
  group_by(sector, component) |>
  summarise(
    mean_v = mean(flux),
    ci95   = qt(0.975, df = n() - 1) * sd(flux) / sqrt(n()),
    .groups = "drop"
  )

# Regression for panel c
lm_c <- lm(NBE ~ T_anom_C, data = eco_df)
r2_c <- summary(lm_c)$r.squared
p_c_val <- summary(lm_c)$coefficients["T_anom_C", "Pr(>|t|)"]

# ---- Panel a: Regional carbon flux decomposition (all replicates + mean +/- 95% CI) ----
pal_sec <- c("Intact West (<10% defor.)" = col_ok[1], "Deforested SE (>30% defor.)" = col_ok[2])
pd <- position_dodge(width = 0.52)

p_a <- ggplot(flux_long, aes(component, flux, fill = sector, colour = sector)) +
  geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.4, linetype = "22") +
  geom_point(position = position_jitterdodge(jitter.width = 0.12, dodge.width = 0.52, seed = 4),
             shape = 21, fill = "white", size = 1.45, stroke = 0.42, alpha = 0.85) +
  geom_errorbar(data = flux_sum, aes(y = mean_v, ymin = mean_v - ci95, ymax = mean_v + ci95),
                position = pd, width = 0.14, linewidth = 0.55, colour = "black") +
  geom_point(data = flux_sum, aes(y = mean_v, shape = sector),
             position = pd, size = 2.6, colour = "black", stroke = 0.5) +
  note(0.58, 244, "Net source (+)", hjust = 0, colour = col_ok[2], size = 1.85) +
  note(0.58, -114, "Net sink (\u2212)", hjust = 0, colour = col_ok[1], size = 1.85) +
  scale_fill_manual(values = pal_sec, name = NULL) +
  scale_colour_manual(values = pal_sec, guide = "none") +
  scale_shape_manual(values = c(21, 22), name = NULL) +
  scale_y_continuous(breaks = seq(-100, 250, 50), labels = lab_minus(0)) +
  labs(x = NULL, y = "Carbon flux (g C m\u207b\u00b2 yr\u207b\u00b9)") +
  coord_cartesian(xlim = c(0.45, 3.55), ylim = c(-128, 260), expand = FALSE) +
  theme_natsci_native_ticks() +
  theme(
    legend.position = c(0.98, 0.97),
    legend.justification = c(1, 1),
    legend.text = element_text(size = 5.4),
    legend.key.size = unit(2.6, "mm")
  )

# ---- Panel b: 2010-2024 annual NBE trajectory highlighting El Nino droughts ----
p_b <- ggplot(eco_df, aes(year, NBE, colour = sector, fill = sector)) +
  annotate("rect", xmin = 2014.6, xmax = 2016.4, ymin = -Inf, ymax = Inf, fill = "#F6E7DC", alpha = 0.85) +
  annotate("rect", xmin = 2022.6, xmax = 2024.4, ymin = -Inf, ymax = Inf, fill = "#F6E7DC", alpha = 0.85) +
  geom_hline(yintercept = 0, colour = "grey45", linewidth = 0.35, linetype = "22") +
  geom_line(linewidth = 0.65) +
  geom_point(aes(shape = sector), colour = "black", size = 1.85, stroke = 0.38) +
  note(2015.5, 198, "2015\u201316\ndrought", colour = "#8C4214", size = 1.75) +
  note(2023.4, 198, "2023\u201324\ndrought", colour = "#8C4214", size = 1.75) +
  scale_colour_manual(values = pal_sec, guide = "none") +
  scale_fill_manual(values = pal_sec, guide = "none") +
  scale_shape_manual(values = c(21, 22), guide = "none") +
  scale_x_continuous(breaks = seq(2010, 2024, 4), labels = lab_minus(0)) +
  scale_y_continuous(breaks = seq(-100, 200, 50), labels = lab_minus(0)) +
  labs(x = "Year", y = "Net biome exchange, NBE\n(g C m\u207b\u00b2 yr\u207b\u00b9)") +
  ticks_in(c(2009.4, 2024.8), c(-115, 225), seq(2010, 2024, 4), seq(-100, 200, 50),
           2010:2024, seq(-100, 200, 25), W = 82, H = 48) +
  theme_natsci()

# ---- Panel c: Dry-season warming vs. NBE coloured by deforestation % ----
p_c <- ggplot(eco_df, aes(T_anom_C, NBE)) +
  geom_hline(yintercept = 0, colour = "grey65", linewidth = 0.3, linetype = "22") +
  geom_smooth(method = "lm", se = TRUE, colour = "grey25", fill = "grey80", linewidth = 0.55) +
  geom_point(aes(fill = defor_pct, shape = sector), size = 2.0, colour = "black", stroke = 0.38) +
  note(-0.25, 185, sprintf("R\u00b2 = %.2f, P = %.1e\n(n = %d site-years)", r2_c, p_c_val, nrow(eco_df)),
       hjust = 0, colour = "grey20", size = 1.85) +
  scale_fill_gradientn(colours = pal_seq(256, "viridis"), limits = c(0, 42),
                       guide = colourbar_nat("Deforestation (%)", height_mm = 32)) +
  scale_shape_manual(values = c(21, 22), guide = "none") +
  scale_x_continuous(breaks = seq(0, 2.0, 0.5), labels = lab_minus(1)) +
  scale_y_continuous(breaks = seq(-100, 200, 100), labels = lab_minus(0)) +
  labs(x = "Dry-season temperature anomaly (\u00b0C)", y = "NBE (g C m\u207b\u00b2 yr\u207b\u00b9)") +
  ticks_in(c(-0.35, 2.15), c(-115, 215), seq(0, 2.0, 0.5), seq(-100, 200, 100),
           seq(-0.25, 2.0, 0.25), seq(-100, 200, 50), W = 70, H = 46) +
  theme_natsci() +
  theme(legend.position = "right")

fig <- (p_a | (p_b / p_c)) + plot_layout(widths = c(1.0, 1.12)) +
  plot_annotation(tag_levels = "a")

save_natsci(fig, file.path(OUT_DIR, "fig04_ecology_environmental_data"), width_mm = 183, height_mm = 104)
