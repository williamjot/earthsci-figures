# ==============================================================================
# 03_igneous_petrology_data.R — Igneous Petrology & Geochemistry Data Figure (R)
# Total Alkali-Silica (TAS) suite coloured by thermobarometric T (a),
# chondrite-normalised REE spidergram contrasting mafic recharge vs. evolved
# host with Eu anomaly (b), and EPMA plagioclase core-to-rim %An zoning (c).
# ==============================================================================

args <- commandArgs(trailingOnly = FALSE)
script_path <- sub("^--file=", "", args[grep("^--file=", args)])
ROOT <- if (length(script_path)) dirname(dirname(normalizePath(script_path))) else "."
source(file.path(ROOT, "R", "style_earthsci.R"))

set.seed(602)
OUT_DIR <- file.path(ROOT, "gallery")
SRC_DIR <- file.path(ROOT, "gallery", "source_data")
dir.create(SRC_DIR, showWarnings = FALSE, recursive = TRUE)

col_ok <- pal_okabe(4)

# ---- 1. Synthetic TAS suite ----
n_s <- 65
sio2 <- runif(n_s, 49.0, 72.5)
alk  <- 2.2 + 0.25 * (sio2 - 48) - 0.0028 * (sio2 - 48)^2 + rnorm(n_s, 0, 0.35)
T_C  <- 1140 - 14.5 * (sio2 - 48) + rnorm(n_s, 0, 22)
unit <- ifelse(sio2 < 57, "Mafic recharge", "Evolved host")
tas_df <- tibble(SiO2_wt = sio2, Na2O_K2O_wt = alk, T_C = pmin(1160, pmax(760, T_C)), unit = unit)
write.csv(tas_df, file.path(SRC_DIR, "fig03_igneous_source_tas.csv"), row.names = FALSE)

# ---- 2. Synthetic chondrite-normalised REE spidergram (McDonough & Sun 1995 style) ----
ree_els <- c("La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu")
x_idx <- seq_along(ree_els)
# Basaltic recharge (modestly LREE-enriched, no Eu anomaly) vs. Evolved dacite/rhyolite (steep LREE + Eu trough)
sim_ree <- function(group, base_prof, n_rep = 8) {
  bind_rows(lapply(seq_len(n_rep), function(k) {
    tibble(
      sample_id = paste0(group, "_", k),
      group = group,
      idx = x_idx,
      element = factor(ree_els, levels = ree_els),
      norm_val = base_prof * exp(rnorm(length(ree_els), 0, 0.11))
    )
  }))
}
prof_mafic   <- c(24, 21, 18, 16, 13.5, 13.0, 11.8, 10.6, 9.8, 9.2, 8.6, 8.2, 7.9, 7.7)
prof_evolved <- c(115, 92, 68, 50, 31, 13.5, 22, 18, 15.5, 13.8, 12.6, 11.8, 11.2, 10.9)
ree_df <- bind_rows(sim_ree("Mafic recharge", prof_mafic), sim_ree("Evolved host", prof_evolved))
ree_sum <- ree_df |>
  group_by(group, idx, element) |>
  summarise(med = median(norm_val), lo = quantile(norm_val, 0.10), hi = quantile(norm_val, 0.90), .groups = "drop")
write.csv(ree_df, file.path(SRC_DIR, "fig03_igneous_source_ree.csv"), row.names = FALSE)

# ---- 3. Synthetic EPMA plagioclase zoning transect (%An) ----
dist_um <- seq(0, 480, by = 24)
an_true <- ifelse(dist_um < 220, 56 - 0.035 * dist_um + 1.8 * sin(dist_um / 28),
           ifelse(dist_um < 300, 49 + 0.25 * (dist_um - 220),
                  71 - 0.055 * (dist_um - 300)))
epma_df <- tibble(dist_um = dist_um, An_mol = an_true + rnorm(length(dist_um), 0, 1.3), se_An = 1.6)
dAn_jump <- max(epma_df$An_mol[epma_df$dist_um >= 290]) - min(epma_df$An_mol[epma_df$dist_um <= 220])
write.csv(epma_df, file.path(SRC_DIR, "fig03_igneous_source_plagioclase.csv"), row.names = FALSE)

# ---- Panel a: TAS diagram ----
tas_lines <- tibble(
  x = c(52, 57, 63, 69, 48, 52, 57, 63), y = c(0.5, 0.5, 0.5, 0.5, 5.0, 5.0, 5.9, 7.0),
  xend = c(52, 57, 63, 69, 52, 57, 63, 69), yend = c(5.0, 5.9, 7.0, 8.0, 5.0, 5.9, 7.0, 8.0)
)
p_a <- ggplot(tas_df, aes(SiO2_wt, Na2O_K2O_wt)) +
  geom_segment(data = tas_lines, aes(x = x, y = y, xend = xend, yend = yend), colour = "grey78", linewidth = 0.35, inherit.aes = FALSE) +
  note(50.0, 1.25, "Bas.", colour = "grey55", size = 1.9) +
  note(54.5, 1.25, "Bas. and.", colour = "grey55", size = 1.85) +
  note(60.0, 1.25, "Andesite", colour = "grey55", size = 1.9) +
  note(66.0, 1.25, "Dacite", colour = "grey55", size = 1.9) +
  note(72.0, 1.25, "Rhy.", colour = "grey55", size = 1.9) +
  geom_point(aes(fill = T_C, shape = unit), size = 2.0, stroke = 0.35, colour = "black") +
  annotate("curve", x = 51, y = 5.9, xend = 67, yend = 8.4, curvature = -0.08, colour = "grey38", linewidth = 0.55,
           arrow = arrow(length = unit(1.4, "mm"), type = "closed", angle = 22)) +
  note(65.0, 9.15, "Cooling & fractionation", colour = "grey35", size = 1.95) +
  annotate("point", x = 49.0, y = c(9.45, 8.65), shape = c(21, 22), size = 1.9, fill = "white", colour = "black") +
  note(50.2, 9.45, "Mafic recharge", hjust = 0, colour = "black", size = 1.9) +
  note(50.2, 8.65, "Evolved host", hjust = 0, colour = "black", size = 1.9) +
  scale_fill_gradientn(colours = pal_seq(256, "magma"), limits = c(750, 1170),
                       guide = colourbar_nat("Temperature (\u00b0C)", height_mm = 42)) +
  scale_shape_manual(values = c("Mafic recharge" = 21, "Evolved host" = 22), guide = "none") +
  scale_x_continuous(breaks = seq(50, 75, 5), labels = lab_minus(0)) +
  scale_y_continuous(breaks = seq(2, 10, 2), labels = lab_minus(0)) +
  labs(x = "SiO\u2082 (wt%)", y = "Na\u2082O + K\u2082O (wt%)") +
  ticks_in(c(47.5, 74.5), c(0.5, 10.2), seq(50, 70, 5), seq(2, 10, 2),
           seq(48, 74, 2.5), seq(1, 10, 1), W = 74, H = 72) +
  theme_natsci() +
  theme(legend.position = "right")

# ---- Panel b: Chondrite-normalised REE spidergram ----
pal_ree <- c("Mafic recharge" = col_ok[2], "Evolved host" = col_ok[1])
p_b <- ggplot(ree_sum, aes(idx, med, colour = group, fill = group)) +
  geom_ribbon(aes(ymin = lo, ymax = hi), alpha = 0.22, colour = NA) +
  geom_line(linewidth = 0.7) +
  geom_point(aes(shape = group), colour = "black", size = 1.75, stroke = 0.35) +
  note(6.0, 5.8, "Plagioclase\nEu/Eu* < 1", colour = col_ok[1], size = 1.85) +
  note_arrow(6.0, 7.6, 6.0, 11.4, curv = 0, colour = col_ok[1], lw = 0.38) +
  scale_colour_manual(values = pal_ree, name = NULL) +
  scale_fill_manual(values = pal_ree, name = NULL) +
  scale_shape_manual(values = c("Mafic recharge" = 21, "Evolved host" = 22), name = NULL) +
  scale_x_continuous(breaks = x_idx, labels = ree_els) +
  scale_y_log10(breaks = c(5, 10, 30, 100), labels = c("5", "10", "30", "100")) +
  labs(x = "Rare Earth Elements (REE)", y = "Sample / Chondrite") +
  coord_cartesian(xlim = c(0.6, 14.4), ylim = c(4.5, 180), expand = FALSE) +
  theme_natsci_native_ticks() +
  theme(
    axis.text.x = element_text(size = 5.4),
    legend.position = c(0.98, 0.97),
    legend.justification = c(1, 1),
    legend.text = element_text(size = 5.6)
  )

# ---- Panel c: Plagioclase core-to-rim %An profile ----
p_c <- ggplot(epma_df, aes(dist_um, An_mol)) +
  annotate("rect", xmin = 220, xmax = 300, ymin = -Inf, ymax = Inf, fill = "#F6E4DC", alpha = 0.85) +
  geom_errorbar(aes(ymin = An_mol - se_An, ymax = An_mol + se_An), width = 0, linewidth = 0.35, colour = "grey45") +
  geom_line(colour = col_ok[1], linewidth = 0.55) +
  geom_point(shape = 21, fill = col_ok[1], colour = "black", size = 1.8, stroke = 0.35) +
  note(110, 79, "Oscillatory core", colour = "grey35", size = 1.9) +
  note(260, 79, "Sieve\nzone", colour = col_ok[2], size = 1.9) +
  note(395, 79, "Recharge rim", colour = "grey35", size = 1.9) +
  note(16, 42, sprintf("Jump: +%.0f mol%% An (EPMA \u00b11\u03c3)", dAn_jump), hjust = 0, colour = col_ok[2], size = 1.9) +
  scale_x_continuous(breaks = seq(0, 480, 120), labels = lab_minus(0)) +
  scale_y_continuous(breaks = seq(40, 80, 10), labels = lab_minus(0)) +
  labs(x = "Core-to-rim distance (\u03bcm)", y = "Plagioclase An (mol%)") +
  ticks_in(c(-15, 495), c(38, 84), seq(0, 480, 120), seq(40, 80, 10),
           seq(0, 480, 60), seq(40, 80, 5), W = 82, H = 46) +
  theme_natsci()

fig <- (p_a | (p_b / p_c)) + plot_layout(widths = c(1.08, 1.05)) +
  plot_annotation(tag_levels = "a")

save_natsci(fig, file.path(OUT_DIR, "fig03_igneous_petrology_data"), width_mm = 183, height_mm = 104)
