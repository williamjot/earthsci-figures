---
name: geochronology
description: >
  Process, interpret and plot geochronological and thermochronological data
  with IsoplotR (Vermeesch 2018, github.com/pvermees/IsoplotR). Use this
  skill when (1) computing U-Pb concordia, discordia and weighted-mean ages
  with MSWD, (2) Ar-Ar, Rb-Sr, Sm-Nd, Lu-Hf or Re-Os isochrons, (3)
  detrital zircon KDEs, MDS and maximum depositional ages, (4) closure
  temperatures and thermal-history modelling (HeFTy, QTQt), (5) diffusion
  chronometry from zoning profiles, or (6) linking ages to P-T paths.
license: Apache-2.0
category: geomodels
metadata:
  display-name: Geochronology (IsoplotR)
  adapted-from: scgpt (Claude Science bundled skill, Apache-2.0) - section layout and tone; domain content replaced
  verification: IsoplotR functions read.data, concordia, weightedmean, isochron, kde, radialplot and age are long-standing, but the read.data format codes differ by method; check ?read.data in the installed version. Not executed here.
  third_party:
    - kind: software
      name: IsoplotR
      provider: P. Vermeesch, UCL
      license: GPL-3.0
      info_url: https://www.ucl.ac.uk/~ucfbpve/isoplotr/
---

# Geochronology — IsoplotR

IsoplotR is the open reference toolbox for radiometric geochronology:
concordia and discordia, weighted means, isochrons, KDEs, radial and MDS plots
for most decay systems. The statistics are standard; the judgement is in what an
age means. Every age needs four things: **system, mineral and method** (with lab
and reference materials), **uncertainty with its level** (2σ / 95 % and whether
systematic errors are included), **statistics** (n accepted / n analysed, MSWD,
p-value, rejection criteria fixed before seeing the result), and **geological
meaning** (crystallization, metamorphic growth, cooling, inheritance, maximum
depositional age).

## Prerequisites

| Requirement | Minimum |
| ----------- | ------- |
| R           | 4.x with `install.packages("IsoplotR")` |
| Data        | isotope ratios with uncertainties and error correlations in the column layout IsoplotR expects |

## How to run

### Loading data

```r
library(IsoplotR)
d  <- read.data("upb.csv", method = "U-Pb", format = 5)   # check format codes: ?read.data
```

### Ages and plots

```r
concordia(d, type = 1, show.age = 2)    # Wetherill; show.age: 1 concordia age, 2 discordia
wm <- weightedmean(age(d, type = 4))    # choose the age type deliberately
kde(d); radialplot(d)                    # detrital and dispersed data
ar <- read.data("arar.csv", method = "Ar-Ar", format = 3); isochron(ar)
```

Discordance: state the definition (e.g. concordia distance in log-ratio space,
Vermeesch 2021) and the cut-off. For young zircon use ²⁰⁶Pb/²³⁸U ages, for old
²⁰⁷Pb/²⁰⁶Pb, and justify the switch age. Maximum depositional age: youngest single
grain, youngest graphical peak, YC2σ, weighted mean of the youngest population, or
the maximum-likelihood age (Vermeesch 2021) — report which and n; the youngest
single grain is biased young by Pb loss. Provenance: KDEs with one bandwidth rule,
MDS, K–S or Kuiper tests with caveats on n.

Thermochronology: Dodson (1973) closure temperature Tc = (E/R) / ln(A τ D0/a²) with
τ = R Tc² / (E · dT/dt) and geometry factor A = 55 (sphere), 27 (cylinder), 8.7
(plane sheet); solve iteratively with stated E, D0, a and cooling rate. Inverse
thermal histories with HeFTy or QTQt: report constraint boxes, kinetic models
(RDAAM, ZRDAAM, annealing models) and path envelopes. Diffusion chronometry: fit a
diffusion model with temperature-dependent D (e.g. Fe–Mg in olivine, Dohmen &
Chakraborty 2007), account for crystal orientation and the initial profile, and
propagate T uncertainty (timescales are log-normal). Link ages to P–T only
through textures and trace elements (monazite in garnet, Ti-in-zircon,
Zr-in-rutile, REE partitioning) and state the link for every point on a P–T–t path.

## Output format

An age table (sample, mineral, method, age ± 2σ, MSWD, n, interpretation), plots
with ellipses at stated confidence, and the R script plus input files.

## Remote compute

Not needed for IsoplotR. Large inverse thermal-history runs (QTQt) can run for
hours; run them as background jobs and keep the input files with the results.

## Gotchas

- Closure temperatures quoted from tables (apatite He ~60–80 °C, zircon He
  ~160–200 °C, biotite Ar ~300–350 °C) depend on cooling rate, grain size and
  radiation damage; compute them when the conclusion depends on the value.
- Ages from different labs or systems are compared only with systematic
  uncertainties included.
- An MSWD far above 1 means excess scatter: a mixed population or underestimated
  errors, not a more precise age.
- Old whole-rock Rb–Sr or K–Ar ages of metamorphosed rocks rarely date
  crystallization; flag them.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `read.data` errors or nonsense ages | Wrong `format` code or column order for the method; check `?read.data` and the example files |
| Concordia age not shown | Data not concordant within uncertainty; use `show.age = 2` (discordia) or report the weighted mean of a chosen age type |
| KDE dominated by one peak | Bandwidth too wide or one sample dominates; set bandwidth explicitly and plot samples separately |

---

**Next:** put ages into the age table of `regional-geology-dossier`, or combine
with `phase-equilibria` P–T estimates for a P–T–t path, plotted with
`geo-figure-style`.
