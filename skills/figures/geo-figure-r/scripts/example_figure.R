# Run from the skill folder: Rscript scripts/example_figure.R  (synthetic data, for testing the helpers)
source("scripts/geo_figure_style.R")
set.seed(1)
# TAS
d <- tibble(SiO2 = runif(25, 46, 72), grp = sample(c("Unit A","Unit B"), 25, TRUE)) |>
  mutate(alk = 1 + 0.12 * (SiO2 - 45) + rnorm(25, 0, .5), MgO = 12 - 0.4 * (SiO2 - 45) + rnorm(25, 0, .6))
pA <- ggplot(d, aes(SiO2, alk)) + tas_base() + geom_point(aes(fill = grp), shape = 21, size = 1.8, stroke = .4) +
  scale_fill_manual(values = c("Unit A" = "#2C7FB8", "Unit B" = "#F03B20"), name = NULL) +
  ticks_in(c(35, 80), c(0, 16), seq(40, 80, 10), seq(0, 16, 4), seq(35, 80, 5), seq(0, 16, 2), W = 60, H = 45) +
  theme_geo() + theme(legend.position = c(.02, .98), legend.justification = c(0, 1))
# Harker
pB <- ggplot(d, aes(SiO2, MgO)) + geom_point(aes(fill = grp), shape = 21, size = 1.8, stroke = .4, show.legend = FALSE) +
  scale_fill_manual(values = c("Unit A" = "#2C7FB8", "Unit B" = "#F03B20")) +
  labs(x = expression(SiO[2]~"(wt%)"), y = "MgO (wt%)") +
  ticks_in(c(44, 74), c(0, 14), seq(45, 70, 5), seq(0, 14, 2), W = 60, H = 45) + theme_geo()
# REE spider (chondrite)
ppm <- c(La=30, Ce=60, Pr=7, Nd=30, Sm=6, Eu=1.2, Gd=5.5, Tb=.8, Dy=5, Ho=1, Er=2.8, Tm=.4, Yb=2.6, Lu=.4)
long <- bind_rows(tibble(sample="S1", element=names(ppm), ppm=ppm), tibble(sample="S2", element=names(ppm), ppm=ppm*seq(.5,1.4,length.out=14)))
nr <- normalise(long, "CI_MS95"); stopifnot(abs(nr$norm[1] - 30/0.237) < 1e-9)
cat("Eu/Eu* =", round(eu_anomaly(ppm), 3), "\n")
pC <- ggplot(nr, aes(element, norm, group = sample)) + geom_line(aes(colour = sample), linewidth = .4) +
  geom_point(aes(fill = sample), shape = 21, size = 1.5, stroke = .3) + scale_y_log10() +
  scale_colour_manual(values = c(S1="black", S2="grey50"), aesthetics = c("colour","fill"), name = NULL) +
  labs(x = NULL, y = "Sample / CI chondrite") + theme_geo() +
  theme(axis.ticks = element_line(linewidth = .4), axis.ticks.length = unit(-1, "mm"), legend.position = c(.9,.85), axis.text.x = element_text(size = 5.5))
# Ternary AFM (no boundary curve plotted: add Irvine & Baragar 1971 from the source table)
afm <- tibble(A = runif(20, 5, 30), F = runif(20, 20, 60), M = runif(20, 10, 50))
xy <- ternary_xy(afm$F, afm$A, afm$M)
pD <- ggplot(xy, aes(tx, ty)) + ternary_frame(c("F", "A", "M")) + geom_point(shape = 21, fill = "grey70", size = 1.5, stroke = .3)
# Isochron (York)
t_true <- 1.2e9; lam <- 1.42e-11; m <- exp(lam * t_true) - 1
x <- runif(8, 0.2, 3); y <- 0.7045 + m * x
sx <- .01 * x; sy <- 5e-5 + .0002 * y; xo <- x + rnorm(8, 0, sx); yo <- y + rnorm(8, 0, sy)
f <- york_fit(xo, yo, sx, sy)
age <- log(1 + f$slope) / lam / 1e6
cat(sprintf("slope %.5f (true %.5f)  age %.0f Ma  MSWD %.2f\n", f$slope, m, age, f$mswd))
pE <- ggplot(tibble(xo, yo, sx, sy), aes(xo, yo)) +
  geom_abline(intercept = f$intercept, slope = f$slope, colour = "grey40", linewidth = .4) +
  geom_errorbar(aes(ymin = yo - 2*sy, ymax = yo + 2*sy), width = 0, linewidth = .3) +
  geom_errorbar(aes(xmin = xo - 2*sx, xmax = xo + 2*sx), width = 0, linewidth = .3) +
  geom_point(shape = 21, fill = "white", size = 1.5, stroke = .4) +
  note(0.15, 0.752, sprintf("%.0f ± %.0f Ma (2σ)\nMSWD = %.2f, n = %d", age, 2*f$s_slope/(1+f$slope)/lam/1e6, f$mswd, f$n), hjust = 0) +
  labs(x = expression({}^87*Rb/{}^86*Sr), y = expression({}^87*Sr/{}^86*Sr)) +
  ticks_in(c(0, 3.4), c(0.70, 0.76), seq(0, 3, 1), seq(.70, .76, .02), W = 60, H = 45) + theme_geo()
# P-T path
pt <- tibble(T = c(550, 640, 720, 700, 600), P = c(0.5, 0.8, 0.9, 0.6, 0.35), stage = 1:5)
pF <- ggplot(pt, aes(T, P)) + geom_path(colour = "grey30", linewidth = .5, arrow = arrow(length = unit(1.4,"mm"), type = "closed")) +
  geom_point(aes(fill = stage), shape = 21, size = 1.8, stroke = .3) +
  scale_fill_gradientn(colours = pal_seq(), guide = colourbar_geo("Stage")) +
  labs(x = "T (°C)", y = "P (GPa)") + ticks_in(c(500, 800), c(0.2, 1.1), seq(500, 800, 100), seq(.2, 1, .2), W = 60, H = 45) + theme_geo()
# Rose diagram (strikes, bidirectional)
strk <- c(rnorm(60, 40, 12), rnorm(30, 130, 10)) %% 180
rose <- tibble(az = c(strk, strk + 180) %% 360)
pG <- ggplot(rose, aes(az)) + geom_histogram(breaks = seq(0, 360, 10), fill = "grey60", colour = "black", linewidth = .2) +
  coord_polar(start = 0) + scale_x_continuous(breaks = seq(0, 315, 45), limits = c(0, 360)) +
  labs(x = NULL, y = NULL) + theme_geo() + theme(panel.border = element_blank(), axis.text.y = element_blank())
# Glacier front time series with ribbon
ts <- tibble(yr = 2000:2024, pos = -cumsum(rnorm(25, .25, .15)), se = .1)
pH <- ggplot(ts, aes(yr, pos)) + geom_ribbon(aes(ymin = pos - 2*se, ymax = pos + 2*se), fill = "grey85") +
  geom_line(linewidth = .45) + labs(x = "Year", y = "Front position (km)") +
  ticks_in(c(1999, 2025), c(-8, 1), seq(2000, 2020, 10), seq(-8, 0, 2), seq(2000, 2025, 5), W = 60, H = 45) + theme_geo()
fig <- (pA | pB | pC) / (pD | pE | pF) / (pG | pH | plot_spacer()) + plot_annotation(tag_levels = "a")
save_pub(fig, "example_figure", 183, 170)
cat("files:", list.files(pattern = "example_figure"), "\n")
