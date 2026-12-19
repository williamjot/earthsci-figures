---
name: gnss-strain
description: >
  Use GNSS station velocities and time series for tectonics and glaciology -
  reference frames (ITRF2020, plate-fixed frames, Euler poles), time-series
  models (trend, seasonal terms, offsets, postseismic and GIA signals),
  realistic velocity uncertainties with coloured noise, Euler-pole
  estimation and residuals, and strain-rate fields from velocities
  (dilatation, maximum shear, rotation). Reach for this skill to compute
  interseismic strain rates, test block or plate models, compare geodetic
  and seismic deformation, or interpret bedrock GNSS uplift near ice
  sheets and glaciers. Ships a tested velocity-gradient helper.
license: Apache-2.0
category: geomodels
metadata:
  display-name: GNSS velocities and strain
  adapted-from: esmfold2 (Claude Science bundled skill, Apache-2.0) - section layout and tone; domain content replaced
  verification: Velocity-gradient helper recovers a synthetic linear field exactly (tested 2026-12-19). Data-provider routes must be taken from the providers' pages at run time; no URLs are hard-coded.
---

# GNSS velocities and strain

## Install

NumPy, pandas and SciPy are enough for the helpers here. For time-series noise
analysis use a dedicated tool (e.g. Hector, Bos et al. 2013); for plotting see
`geo-maps`.

## Usage — velocities to strain rates

```python
import numpy as np
def velgrad(xy, v, w=None):
    """xy (n,2) metres in a local projected frame, v (n,2) m/yr.
    Returns L (2x2, 1/yr) and translation t from weighted least squares."""
    n = len(xy); A = np.zeros((2*n, 6)); b = v.reshape(-1)
    for i, (x, y) in enumerate(xy):
        A[2*i]   = [1, 0, x, y, 0, 0]
        A[2*i+1] = [0, 1, 0, 0, x, y]
    W = np.eye(2*n) if w is None else np.diag(np.repeat(w, 2))
    p = np.linalg.lstsq(np.sqrt(W) @ A, np.sqrt(W) @ b, rcond=None)[0]
    return np.array([[p[2], p[3]], [p[4], p[5]]]), p[:2]
```

Check: a synthetic field v = L0 x with known L0 must be recovered exactly. Then
ε̇ = (L + Lᵀ)/2, ω = (L − Lᵀ)/2; derive principal rates and azimuths, dilatation
(ε̇11 + ε̇22), maximum shear and the second invariant. Solve per triangle or per
neighbourhood; gridded methods (e.g. Shen et al. 2015 weighting) trade resolution
for stability — state the smoothing distance and mask areas with sparse stations.

## Data sources

Time series and velocity solutions from processing centres (e.g. Nevada Geodetic
Laboratory, EarthScope/GAGE, EUREF) and national and regional networks (e.g.
GEONET in Japan, RBMC in Brazil, RENAG in France, POLENET in Antarctica and
Greenland). Record solution name, reference frame and version; transform every
field to one frame (ITRF2020 or a plate-fixed frame) before combining.

## Time-series model

x(t) = a + b t + Σ [c_k sin(2π k t) + d_k cos(2π k t)] + Σ offsets (equipment
changes, earthquakes) + postseismic terms (log or exp). Require ≥ 2.5–3 years for
a usable velocity.

## Euler poles and plate frames

Rigid-plate velocity v = ω × r. Estimate ω by weighted least squares from stations
on the stable plate; report the station selection, reduced χ² and residuals, and
compare with published poles (e.g. the ITRF2020 plate motion model, Altamimi et
al. 2023).

## Gotchas

- **White-noise formal errors are too small by factors of several.** Use power-law
  + white noise models (Williams 2003; Bos et al. 2013) and report the noise model.
- **Near ice sheets and glaciers, vertical rates mix GIA and the elastic response
  to present-day ice loss.** Separate them with models and say which.
- **Short series alias seasonal signals into the trend.** Below ~2.5 years, do not
  report a velocity without a caveat.
- **Frames.** Combining fields in different frames creates fake strain; transform first.

---

**Next:** compare geodetic strain rates with Kostrov-summed seismic strain from
`seismotectonics`, and map velocities and principal-axis crosses with `geo-maps`.
