---
name: geochem-data-analysis
description: >
  Statistical and graphical analysis of whole-rock, mineral and isotope
  geochemistry with pyrolite (Williams et al. 2020,
  github.com/morganjwilliams/pyrolite) and pandas - compositional data
  analysis (closure, ALR/CLR/ILR log-ratios), normalisation to chondrite,
  primitive mantle or MORB, REE and spider diagrams, TAS and discrimination
  diagrams, anomalies, PCA, clustering and outlier detection on log-ratio
  data. Reach for this skill for any geochemical dataset larger than a few
  samples, or to compare data with GEOROC, EarthChem or PetDB compilations.
license: Apache-2.0
metadata:
  display-name: Geochemical data analysis (pyrolite)
  adapted-from: scvi-tools (Claude Science bundled skill, Apache-2.0) - section layout and tone; domain content replaced
  verification: pyrolite 0.3.10 accessors (pyrochem.normalize_to, pyrochem.REE, pyroplot.spider, pyroplot.REE), pyrolite.plot.templates.TAS, pyrolite.comp.codata (ALR, CLR, ILR) and reference compositions (Chondrite_PON, PM_PON, NMORB_Gale2013) checked, and the examples below run on synthetic data, on 2026-12-19.
  third_party:
    - kind: software
      name: pyrolite
      provider: M. Williams and contributors
      license: MIT
      info_url: https://github.com/morganjwilliams/pyrolite
---

# Geochemical data analysis — pyrolite

pyrolite adds geochemistry-aware accessors to pandas (`df.pyrochem`,
`df.pyroplot`), reference compositions for normalisation, classification
templates and compositional-data transforms. Geochemical data are
**compositional** — closed to 100 % — so correlations, PCA and clustering on raw
percentages are spurious (Aitchison 1986). Transform first, and keep raw data
untouched with a log of every cleaning step.

## How to run

### Compositional transforms — before any statistics

```python
import pandas as pd
from pyrolite.comp.codata import CLR, ILR, ALR
X = df[["SiO2","TiO2","Al2O3","FeOT","MgO","CaO","Na2O","K2O"]]
X = X.div(X.sum(axis=1), axis=0)          # close
Z = pd.DataFrame(CLR(X.values), index=X.index, columns=X.columns)   # then PCA, clustering
```

Use ILR when a method needs full-rank data; report the transform.

### Normalisation, REE and spider diagrams

```python
import pyrolite.geochem, pyrolite.plot   # registers df.pyrochem / df.pyroplot accessors
ree = df.pyrochem.REE                      # REE columns present
norm = ree.pyrochem.normalize_to("Chondrite_PON", units="ppm")
ax = norm.pyroplot.REE(unity_line=True)    # REE pattern
ax = df.pyrochem.normalize_to("PM_PON", units="ppm").pyroplot.spider()   # multi-element
from pyrolite.plot.templates import TAS
ax = TAS(add_labels=True); ax.scatter(df["SiO2"], df["Na2O"] + df["K2O"])
```

Name the normalising composition in the axis label ("sample / CI chondrite
(Palme & O'Neill 2014)"). Anomalies with the formula stated, e.g.
Eu/Eu* = Eu_N / √(Sm_N × Gd_N).

### Tectonic discrimination diagrams

Pearce-type diagrams (Pearce et al. 1984; Pearce 2008 Th/Yb–Nb/Yb) were calibrated
on specific rock types and settings; they misclassify altered, evolved, crustally
contaminated or cumulate rocks. Use them as one line of evidence, check rock-type
applicability, and prefer immobile-element ratio diagrams. Machine-learning
classifiers trained on compilations inherit their biases: report accuracy on
held-out data and the training set.

## Multivariate exploration

PCA on CLR data (variance explained and loadings), hierarchical or k-means
clustering on CLR/ILR with a stated criterion for the number of clusters
(silhouette), robust outlier detection (Mahalanobis on ILR with robust covariance).
Clusters are hypotheses to check against petrography and field relations, not
results by themselves. Compare with compilations pulled through `geo-data-sources`
(same rock type, setting, age) as density contours (`pyroplot.density`,
`heatscatter`), with n and filters stated.

## Output format

| Output | What |
|---|---|
| Clean data table + change log | Units harmonised, below-detection values as NaN, replicates averaged, duplicates removed |
| Transformed table | CLR/ILR coordinates with the transform named |
| Figures | REE/spider/TAS/discrimination plots with normalising reservoir and sources in labels |
| Statistics table | Method, parameters, variance explained, cluster sizes |

## Remote compute

Not needed: datasets of up to millions of analyses fit in memory on a laptop.

## Gotchas

| Gotcha | What happens / fix |
|---|---|
| Statistics on raw wt% | Spurious negative correlations from closure; transform to log-ratios first. |
| Below-detection values set to 0 | Breaks log-ratios and biases means; keep as NaN or use censored-data methods. |
| Mobile elements in altered rocks | K, Rb, Ba, Sr, U move during alteration; rely on Zr, Ti, Nb, Y, REE, Th and check LOI. |
| Classification on hydrous totals | TAS uses anhydrous compositions renormalised to 100 %; renormalise first and say whether Fe is FeOt. |

## Troubleshooting

| Symptom | Fix |
|---|---|
| `AttributeError: 'DataFrame' object has no attribute 'pyrochem'` | Import `pyrolite.geochem` (and `pyrolite.plot` for `pyroplot`) to register the accessors. |
| REE pattern missing elements | Column names not recognised (e.g. `La_ppm`); rename to element symbols or parse with `pyrochem.parse_chem`. |
| Normalised values off by 10⁴ | Units mismatch (wt% vs ppm); pass the right `units` or convert. |

---

**Next:** plot publication figures with `geo-figure-style`, and use the cleaned
compositions as inputs to `magma-modelling` or `phase-equilibria`.
