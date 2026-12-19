---
name: structural-geology
description: >
  Analyse orientation and kinematic data in structural geology with
  mplstereonet (Kington, github.com/joferkington/mplstereonet) and NumPy -
  stereonets (poles, great circles, density contours, mean vectors, fold
  axes from girdles), strike/dip and trend/plunge conventions, fault-slip
  data and paleostress inversion (right dihedra, linear least-squares
  inversion with bootstrap), strain analysis (Rf/phi, Fry, Flinn/Lode),
  shear-zone kinematics and cross-section balancing basics. Reach for this
  skill whenever field or map structural measurements must be plotted,
  summarised statistically or inverted.
license: Apache-2.0
category: geomodels
metadata:
  display-name: Structural geology (mplstereonet)
  adapted-from: diffdock (Claude Science bundled skill, Apache-2.0) - section layout and tone; domain content replaced
  verification: mplstereonet 0.6.3 functions subplots, fit_girdle, fit_pole, pole2plunge_bearing, find_mean_vector and axes methods pole, plane, line, rake, density_contourf checked, and the example below run, in a test environment on 2026-12-19.
---

# Structural geology (mplstereonet)

mplstereonet adds equal-area and equal-angle stereonet axes to matplotlib, with
plotting, contouring and fitting functions for planes and lines. The analysis
around it — conventions, domains, fault-slip quality and inversion — is where
structural datasets go wrong, so this skill fixes those first.

## Running it

```python
import matplotlib.pyplot as plt
import mplstereonet as mpl
fig, ax = mpl.subplots(figsize=(4, 4))           # equal-area, lower hemisphere
ax.pole(strikes, dips, "ko", ms=3)               # poles to planes (RHR strikes)
ax.density_contourf(strikes, dips, measurement="poles", cmap="Greys")
ax.plane(s_mean, d_mean, "r-", lw=1)             # a great circle
ax.line(plunges, trends, "b^", ms=4)             # lineations: plunge first, then trend
ax.grid(True)
# Fold axis from bedding poles (best-fit girdle): fit_girdle returns strike/dip of the girdle plane
g_strike, g_dip = mpl.fit_girdle(strikes, dips)
axis_plunge, axis_trend = mpl.pole2plunge_bearing(g_strike, g_dip)  # pole to girdle = fold axis
```

Mean orientation of a cluster: `mpl.fit_pole(strikes, dips)` (mean plane) or
`mpl.find_mean_vector` for lines. Report n, eigenvalue ratios (cluster vs girdle,
Woodcock 1977) and Fisher statistics (k, α95) for any mean.

Fault-slip data: per fault, the plane, the striation (rake or trend/plunge), the
sense of slip with confidence and the criterion (steps, Riedels, fibres). Right
dihedra (Angelier & Mechler 1977) gives robust P and T fields; inversion for the
reduced stress tensor (σ1, σ2, σ3 and Φ = (σ2 − σ3)/(σ1 − σ3)) under the
Wallace–Bott assumption by linear least squares (Michael 1984) with bootstrap
uncertainty. Established software: Win-Tensor, FaultKin, MyFault; for focal
mechanisms see `seismotectonics`. When reimplementing, benchmark against a
published dataset.

Strain: Rf/φ and Fry methods on stated section orientations, combined to a 3-D
ellipsoid (Flinn, Lode); vorticity (Wk) with method and range. Shear zones:
kinematic indicators with reliability, observed on sections parallel to the
lineation and normal to the foliation. Cross-sections: state balancing
assumptions (line length or area, plane strain, fold model, detachment depth) and
pin lines.

## Strike conventions are silently mixed

Right-hand-rule strike, dip direction and "strike + dip quadrant" all appear in
field books and compilations, and mplstereonet assumes right-hand-rule strikes.
Detect the convention (dip directions sit 90° from RHR strikes; quadrant letters
are explicit), convert explicitly, and record magnetic declination corrections.
Note the argument order for lines: `ax.line(plunge, bearing)`.

## A stress tensor from mixed phases is meaningless

Fault populations commonly record several deformation events. Separate them
first — by field chronology, overprinting striations, or a multi-inverse method —
and say how. Inverting everything together returns a tensor that fits no event.

## Errors worth recognizing

| You see | It means / do this |
|---|---|
| Poles plot 180° from where expected | Dip-direction data entered as strikes (or the reverse); convert. |
| A "girdle" from a single cluster | Too few points or wrong domain pooling; check eigenvalue ratios before calling a fold axis. |
| Inversion misfit large for most faults | Mixed phases, wrong slip senses, or reactivated planes; split the dataset. |

---

**Next:** map structural domains with `geo-maps`, and compare paleostress with
present-day stress from `seismotectonics` or the World Stress Map
(`geo-data-sources`).
