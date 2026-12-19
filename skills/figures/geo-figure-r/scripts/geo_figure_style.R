# geo_figure_style.R — ggplot2 helpers for publication figures in the geosciences.
# source("scripts/geo_figure_style.R")
# Needs: ggplot2, patchwork, dplyr, tidyr, tibble, scales, viridisLite; svglite + ragg for save_pub().
# Reference values are cited inline; check them against the original publications before use.

suppressPackageStartupMessages({
  library(ggplot2); library(patchwork); library(dplyr); library(tidyr); library(tibble); library(scales)
})

FONT  <- if (.Platform$OS.type == "windows") "sans" else "Arial"   # "sans" maps to Arial on Windows
FS    <- 7        # body text, pt
LW_FR <- 0.45     # frame line width

# ---- Theme: full frame, no grid, no axis lines -------------------------------------------
theme_geo <- function(base = FS) theme_classic(base_size = base, base_family = FONT) + theme(
  panel.border = element_rect(fill = NA, colour = "black", linewidth = LW_FR),
  axis.line = element_blank(), axis.ticks = element_blank(), axis.ticks.length = unit(0, "mm"),
  axis.text = element_text(size = base, colour = "black"),
  axis.text.x = element_text(margin = margin(t = 2.5)), axis.text.y = element_text(margin = margin(r = 2.5)),
  axis.title = element_text(size = base + 0.6), legend.key = element_blank(),
  legend.background = element_rect(fill = alpha("white", 0.9), colour = NA),
  legend.text = element_text(size = base - 0.4), legend.key.size = unit(3.2, "mm"),
  strip.background = element_blank(), strip.text = element_text(size = base, face = "bold"),
  plot.tag = element_text(size = 9, face = "bold"), plot.margin = margin(3, 4, 3, 3),
  panel.grid = element_blank())

# ---- Inward major/minor ticks on four sides. W/H = panel size in mm (equal physical length) --
ticks_in <- function(xlim, ylim, xmaj, ymaj, xmin = NULL, ymin = NULL, W = 60, H = 60,
                     Lmaj = 1.4, Lmin = 0.8, lw = 0.4, clip = "on", xlog = FALSE, ylog = FALSE) {
  tx <- if (xlog) log10 else identity; ty <- if (ylog) log10 else identity
  dy <- function(L) L / H * diff(ty(ylim)); dx <- function(L) L / W * diff(tx(xlim))
  inside <- function(v, lim) v[v > lim[1] & v < lim[2]]
  xmaj <- inside(xmaj, xlim); ymaj <- inside(ymaj, ylim)
  xmin <- setdiff(inside(xmin, xlim), xmaj); ymin <- setdiff(inside(ymin, ylim), ymaj)
  seg <- function(x, y, xe, ye) annotate("segment", x = x, y = y, xend = xe, yend = ye, linewidth = lw)
  up <- function(y0, L, s) if (ylog) 10^(log10(y0) + s * dy(L)) else y0 + s * dy(L)
  rt <- function(x0, L, s) if (xlog) 10^(log10(x0) + s * dx(L)) else x0 + s * dx(L)
  out <- list()
  for (s in list(list(v = xmaj, L = Lmaj), list(v = xmin, L = Lmin))) if (length(s$v))
    out <- c(out, seg(s$v, ylim[1], s$v, up(ylim[1], s$L, 1)), seg(s$v, ylim[2], s$v, up(ylim[2], s$L, -1)))
  for (s in list(list(v = ymaj, L = Lmaj), list(v = ymin, L = Lmin))) if (length(s$v))
    out <- c(out, seg(xlim[1], s$v, rt(xlim[1], s$L, 1), s$v), seg(xlim[2], s$v, rt(xlim[2], s$L, -1), s$v))
  c(out, list(coord_cartesian(xlim = xlim, ylim = ylim, expand = FALSE, clip = clip)))
}

# ---- Grey annotations (interpretation is drawn only like this) ---------------------------
GREY_NOTE <- "grey55"
note <- function(x, y, label, hjust = 0.5, vjust = 0.5, size = 2.45, angle = 0, colour = GREY_NOTE, ...)
  annotate("text", x = x, y = y, label = label, hjust = hjust, vjust = vjust, size = size, angle = angle,
           family = FONT, colour = colour, lineheight = 0.9, ...)
note_arrow <- function(x, y, xend, yend, curv = 0.25, colour = GREY_NOTE, lw = 0.55)
  annotate("curve", x = x, y = y, xend = xend, yend = yend, curvature = curv, colour = colour,
           linewidth = lw, arrow = arrow(length = unit(1.4, "mm"), type = "open", angle = 25))

# ---- Colour ------------------------------------------------------------------------------
pal_seq <- function(n = 256) rev(viridisLite::magma(n, begin = 0.08, end = 0.98))   # light -> dark
colourbar_geo <- function(title, ...) guide_colourbar(title = title, title.position = "right",
  title.theme = element_text(angle = 90, size = FS, family = FONT, hjust = 0.5),
  barwidth = unit(2.6, "mm"), barheight = unit(38, "mm"), frame.colour = "black",
  frame.linewidth = 0.4, ticks.colour = "black", ticks.linewidth = 0.4, ...)

# ---- Text with white halo (works with angle). ux/uy in DATA units (~0.5-1 % of axis range) --
halo_text <- function(data, mapping, size = 2.4, ux = 0.3, uy = 0.3, colour = "grey20", ...) {
  ang <- seq(0, 2 * pi, length.out = 17)[-17]
  c(lapply(ang, function(a) geom_text(data = data, mapping = mapping, colour = "white", size = size,
        family = FONT, position = position_nudge(cos(a) * ux, sin(a) * uy), inherit.aes = FALSE, ...)),
    list(geom_text(data = data, mapping = mapping, colour = colour, size = size, family = FONT,
                   inherit.aes = FALSE, ...)))
}
# Label angle matching a line of given slope on a W x H mm panel
line_angle <- function(slope, xlim, ylim, W, H) atan(slope * (H / diff(ylim)) / (W / diff(xlim))) * 180 / pi

# ---- Uncertainty -------------------------------------------------------------------------
wilson <- function(x, n, z = 1.96) { p <- x / n; d <- 1 + z^2 / n; c0 <- (p + z^2 / (2 * n)) / d
  h <- z * sqrt(p * (1 - p) / n + z^2 / (4 * n^2)) / d
  tibble(p = p, lo = pmax(0, c0 - h), hi = pmin(1, c0 + h)) }

# York et al. (2004) straight-line fit with errors in x and y and their correlation (isochrons).
# sx, sy: 1-sigma absolute errors; r: error correlation. Returns slope, intercept, 1-sigma errors, MSWD.
york_fit <- function(x, y, sx, sy, r = 0, tol = 1e-12, maxit = 100) {
  wx <- 1 / sx^2; wy <- 1 / sy^2
  b <- unname(coef(lm(y ~ x))[2])
  for (i in seq_len(maxit)) {
    W  <- wx * wy / (wx + b^2 * wy - 2 * b * r * sqrt(wx * wy))
    Xb <- sum(W * x) / sum(W); Yb <- sum(W * y) / sum(W)
    U <- x - Xb; V <- y - Yb
    beta <- W * (U / wy + b * V / wx - (b * U + V) * r / sqrt(wx * wy))
    b_new <- sum(W * beta * V) / sum(W * beta * U)
    if (abs(b_new - b) < tol * abs(b)) { b <- b_new; break }
    b <- b_new
  }
  W  <- wx * wy / (wx + b^2 * wy - 2 * b * r * sqrt(wx * wy))
  Xb <- sum(W * x) / sum(W); Yb <- sum(W * y) / sum(W); a <- Yb - b * Xb
  U <- x - Xb; V <- y - Yb
  beta <- W * (U / wy + b * V / wx - (b * U + V) * r / sqrt(wx * wy))
  xa <- Xb + beta; xb <- sum(W * xa) / sum(W); u <- xa - xb
  sb <- sqrt(1 / sum(W * u^2)); sa <- sqrt(1 / sum(W) + xb^2 * sb^2)
  mswd <- sum(W * (y - b * x - a)^2) / (length(x) - 2)
  list(slope = b, intercept = a, s_slope = sb, s_intercept = sa, mswd = mswd, n = length(x))
}

# ---- Petrology reference data ------------------------------------------------------------
# TAS fields, Le Bas et al. (1986) / Le Maitre et al. (2002); vertices as tabulated in pyrolite (MIT).
tas_fields <- function() {
  poly <- list(
    Picrobasalt = c(41,3, 45,3, 45,0, 41,0),
    Basalt = c(45,0, 45,5, 52,5, 52,0),
    `Basaltic andesite` = c(52,0, 52,5, 57,5.9, 57,0),
    Andesite = c(57,0, 57,5.9, 63,7, 63,0),
    Dacite = c(63,0, 63,7, 69,8, 77.3,0),
    Rhyolite = c(69,8, 71.8,13.5, 85.9,6.8, 87.5,4.7, 77.3,0),
    Trachybasalt = c(45,5, 49.4,7.3, 52,5),
    `Basaltic trachyandesite` = c(49.4,7.3, 53,9.3, 57,5.9, 52,5),
    Trachyandesite = c(53,9.3, 57.6,11.7, 61,8.6, 63,7, 57,5.9),
    `Trachyte / trachydacite` = c(57.6,11.7, 61,13.5, 63,16.2, 71.8,13.5, 69,8, 63,7, 61,8.6),
    `Tephrite / basanite` = c(41,3, 41,7, 45,9.4, 49.4,7.3, 45,5, 45,3),
    Phonotephrite = c(45,9.4, 48.4,11.5, 53,9.3, 49.4,7.3),
    Tephriphonolite = c(48.4,11.5, 52.5,14, 57.6,11.7, 53,9.3),
    Phonolite = c(52.5,14, 52.5,18, 57,18, 63,16.2, 61,13.5, 57.6,11.7),
    Foidite = c(35,9, 37,14, 52.5,18, 52.5,14, 48.4,11.5, 45,9.4, 41,7, 41,3, 37,3))
  bind_rows(lapply(names(poly), function(n) { v <- poly[[n]]
    tibble(field = n, x = v[c(TRUE, FALSE)], y = v[c(FALSE, TRUE)]) }))
}
# Field codes of Le Bas et al. (1986) at hand-placed positions (field names are too long for the
# narrow fields; spell the codes out in the caption or a key).
TAS_CODES <- tribble(~code, ~field, ~x, ~y,
  "Pc", "Picrobasalt", 43, 1.5,           "B", "Basalt", 48.5, 2.8,
  "O1", "Basaltic andesite", 54.5, 3,     "O2", "Andesite", 60, 3.5,
  "O3", "Dacite", 67, 3.5,                "R", "Rhyolite", 76, 7,
  "S1", "Trachybasalt", 48.8, 5.8,        "S2", "Basaltic trachyandesite", 52.8, 6.9,
  "S3", "Trachyandesite", 58, 8.6,        "T", "Trachyte / trachydacite", 64, 11.5,
  "U1", "Tephrite / basanite", 43.5, 6,   "U2", "Phonotephrite", 49, 9.4,
  "U3", "Tephriphonolite", 52.9, 11.6,    "Ph", "Phonolite", 57.3, 15.2,
  "F", "Foidite", 39, 9)
tas_base <- function(label_size = 2.1) {
  f <- tas_fields()
  list(geom_polygon(data = f, aes(x, y, group = field), fill = NA, colour = "grey60",
                    linewidth = 0.3, inherit.aes = FALSE),
       geom_text(data = TAS_CODES, aes(x, y, label = code), colour = "grey55", size = label_size,
                 family = FONT, fontface = "italic", inherit.aes = FALSE),
       labs(x = expression(SiO[2]~"(wt%)"), y = expression(Na[2]*O + K[2]*O~"(wt%)")))
}

# Normalising values in ppm: CI chondrite (McDonough & Sun 1995) and primitive mantle
# (Sun & McDonough 1989), as tabulated in pyrolite (MIT). State which set you use in the caption.
REE <- c("La","Ce","Pr","Nd","Sm","Eu","Gd","Tb","Dy","Ho","Er","Tm","Yb","Lu")
NORM <- list(
  CI_MS95 = c(La=0.237, Ce=0.613, Pr=0.0928, Nd=0.457, Sm=0.148, Eu=0.0563, Gd=0.199, Tb=0.0361,
              Dy=0.246, Ho=0.0546, Er=0.160, Tm=0.0247, Yb=0.161, Lu=0.0246),
  PM_SM89 = c(Cs=0.032, Rb=0.635, Ba=6.989, Th=0.085, U=0.021, Nb=0.713, Ta=0.041, K=250, La=0.687,
              Ce=1.775, Pb=0.185, Pr=0.276, Sr=21.1, P=95, Nd=1.354, Zr=11.2, Hf=0.309, Sm=0.444,
              Eu=0.168, Ti=1300, Gd=0.596, Tb=0.108, Dy=0.737, Y=4.55, Ho=0.164, Er=0.48, Tm=0.074,
              Yb=0.493, Lu=0.074))
SPIDER_ORDER <- c("Cs","Rb","Ba","Th","U","Nb","Ta","K","La","Ce","Pb","Pr","Sr","P","Nd","Zr",
                  "Hf","Sm","Eu","Ti","Gd","Tb","Dy","Y","Ho","Er","Tm","Yb","Lu")

# Long table (sample, element, ppm) -> normalised values with element as an ordered factor
normalise <- function(long, ref = "CI_MS95", order = if (ref == "CI_MS95") REE else SPIDER_ORDER) {
  v <- NORM[[ref]]
  long |> filter(element %in% intersect(order, names(v))) |>
    mutate(norm = ppm / v[element], element = factor(element, levels = order))
}
eu_anomaly <- function(ppm) {                 # Eu/Eu* = EuN / sqrt(SmN * GdN), chondrite-normalised
  n <- ppm / NORM$CI_MS95[names(ppm)]; unname(n["Eu"] / sqrt(n["Sm"] * n["Gd"])) }

# ---- Ternary helper: (a, b, c) -> Cartesian, apex a at top, b bottom-left, c bottom-right ---
ternary_xy <- function(a, b, c) { s <- a + b + c; a <- a / s; c <- c / s
  tibble(tx = c + a / 2, ty = a * sqrt(3) / 2) }
ternary_frame <- function(labels = c("A", "B", "C"), grid = seq(0.2, 0.8, 0.2), lw = 0.45) {
  h <- sqrt(3) / 2
  g <- bind_rows(lapply(grid, function(t) bind_rows(
    tibble(id = paste0("a", t), x = c(t / 2, 1 - t / 2), y = t * h),
    tibble(id = paste0("b", t), x = c(1 - t, (1 - t) / 2), y = c(0, (1 - t) * h)),
    tibble(id = paste0("c", t), x = c(t, t + (1 - t) / 2), y = c(0, (1 - t) * h)))))
  list(geom_path(data = g, aes(x, y, group = id), colour = "grey88", linewidth = 0.25, inherit.aes = FALSE),
       annotate("polygon", x = c(0, 1, 0.5), y = c(0, 0, h), fill = NA, colour = "black", linewidth = lw),
       annotate("text", x = c(0.5, -0.03, 1.03), y = c(h + 0.04, -0.03, -0.03), label = labels,
                size = 2.6, family = FONT, hjust = c(0.5, 1, 0)),
       coord_equal(xlim = c(-0.1, 1.1), ylim = c(-0.08, h + 0.08), clip = "off"),
       theme_void(base_size = FS, base_family = FONT))
}

# ---- Export ------------------------------------------------------------------------------
save_pub <- function(plot, filename, width_mm = 183, height_mm = 120, dpi = 600) {
  w <- width_mm / 25.4; h <- height_mm / 25.4
  svglite::svglite(paste0(filename, ".svg"), width = w, height = h); print(plot); invisible(dev.off())
  grDevices::cairo_pdf(paste0(filename, ".pdf"), width = w, height = h); print(plot); invisible(dev.off())
  ragg::agg_tiff(paste0(filename, ".tiff"), width = w, height = h, units = "in", res = dpi,
                 compression = "lzw"); print(plot); invisible(dev.off())
  ragg::agg_png(paste0(filename, "_preview.png"), width = w, height = h, units = "in", res = 300)
  print(plot); invisible(dev.off())
}
