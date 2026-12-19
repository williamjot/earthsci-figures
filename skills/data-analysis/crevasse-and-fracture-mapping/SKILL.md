---
name: crevasse-and-fracture-mapping
description: >
  Map and analyse crevasses, rifts, calving fronts and shear-margin damage
  on mountain glaciers, outlet glaciers, ice shelves and ice sheets -
  strain-rate and stress fields from velocity grids (principal strain
  rates, von Mises stress, flow-aligned components), fracture criteria
  (Nye zero-stress, LEFM), damage estimation, and crevasse and front
  mapping from optical (Sentinel-2, Landsat) and SAR (Sentinel-1) imagery.
  Reach for this skill for any study of glacier or ice-shelf fracture,
  calving or rift propagation, from Alpine, Andean, Himalayan and Arctic
  glaciers to Greenland outlet glaciers and Antarctic ice shelves. Ships a
  tested strain-rate helper.
license: Apache-2.0
category: geomodels
metadata:
  display-name: Ice fracture, crevasses and calving
  adapted-from: solublempnn (Claude Science bundled skill, Apache-2.0) - section layout and tone; domain content replaced
  verification: Strain-rate helper tested on synthetic pure-shear and simple-shear fields on 2026-12-19. Deep-learning crevasse and front-delineation models are research code; cite the specific paper and repository used.
---

# Ice fracture, crevasses and calving

Fracture controls how glaciers and ice shelves lose mass and buttressing:
crevasses weaken ice, rifts precede tabular calving, and damaged shear margins
let ice streams speed up. This skill links the observable (crevasse fields,
fronts, rifts in imagery) to the mechanics (strain rate and stress from velocity),
so a map of fractures becomes a test of a stress state rather than a picture.

## Running it

```python
import numpy as np
def strain_rates(vx, vy, dx, dy):
    """vx, vy in m/yr on a regular grid (axis 0 = y, axis 1 = x); dx, dy grid
    spacing in m. Pass dy negative when y decreases with row index (common in
    north-up polar rasters).
    Returns dict of strain-rate components (1/yr) and derived fields."""
    dvx_dy, dvx_dx = np.gradient(vx, dy, dx)
    dvy_dy, dvy_dx = np.gradient(vy, dy, dx)
    exx, eyy = dvx_dx, dvy_dy
    exy = 0.5*(dvx_dy + dvy_dx)
    mean = 0.5*(exx + eyy)
    rad = np.sqrt((0.5*(exx - eyy))**2 + exy**2)
    e1, e2 = mean + rad, mean - rad                      # principal (e1 >= e2)
    theta = 0.5*np.arctan2(2*exy, exx - eyy)              # azimuth of e1 from x-axis
    ee = np.sqrt(0.5*(exx**2 + eyy**2 + (exx + eyy)**2) + exy**2)  # effective incl. ezz = -(exx+eyy)
    return dict(exx=exx, eyy=eyy, exy=exy, e1=e1, e2=e2, theta=theta, eeff=ee)

def flow_aligned(exx, eyy, exy, vx, vy):
    """Rotate into along-flow (lon) / across-flow (trans) / shear components."""
    a = np.arctan2(vy, vx); c, s = np.cos(a), np.sin(a)
    elon = exx*c*c + 2*exy*s*c + eyy*s*s
    etrn = exx*s*s - 2*exy*s*c + eyy*c*c
    eshr = (eyy - exx)*s*c + exy*(c*c - s*s)
    return elon, etrn, eshr
```

Check before real data: for v = (ε̇0 x, −ε̇0 y), `e1 = ε̇0`, `e2 = −ε̇0`,
`exy = 0`; for simple shear v = (γ̇ y, 0), `e1 = −e2 = γ̇/2` at 45°. Velocity
grids come from `ice-sheet-data` (ITS_LIVE, MEaSUREs) or your own feature tracking.

Stress from strain rate (Glen): τ_ij = 2η ε̇_ij with
η = ½ A^(−1/n) ε̇_e^((1−n)/n); von Mises tensile stress σ_vM = √3 B ε̇_e^(1/n),
B = A^(−1/n) (used for calving by Morlighem et al. 2016). State A (temperature).

Fracture criteria: Nye zero-stress crevasse depth d = 2R_xx/(ρi g) plus a water
term for water-filled crevasses (simple; overestimates for closely spaced
crevasses); LEFM with K_IC ≈ 0.1–0.4 MPa m^½ for isolated surface and basal
crevasses. Damage D scales stiffness (B_eff = (1 − D) B); obtain it by inversion
in an SSA model, from imagery proxies, or by evolving it in a model — and say which.

Mapping: optical imagery (Sentinel-2 10 m, Landsat 15 m pan) depends on sun angle
and snow; SAR (Sentinel-1) works through cloud and polar night but needs speckle
filtering. Digitize a manual reference set, then automate (directional texture
filters, CNN/U-Net segmentation, front-delineation models) and report precision
and recall on held-out manual data. Fronts and rift tips need consistent
definitions between scenes. Compare crevasse orientations with e1 (crevasses open
normal to e1) and report the angular misfit.

## The smoothing length decides the answer

Velocity gradients over one pixel are noise; gradients over tens of ice
thicknesses erase the shear margin. Choose the length scale for the question
(a few ice thicknesses for glacier-scale stress, pixel scale only for documenting
local damage), state it, and show that the conclusion survives a factor-of-two change.

## Calving is not one process — keep the controls separate

Tabular calving of ice shelves, serac and cliff failure at tidewater and
lake-terminating glaciers, and frontal melt-undercutting have different metrics
and timescales. Proglacial mélange and sea ice can resist calving seasonally at
some fronts (Amundsen et al. 2010; Robel 2017), bed steps and lake bathymetry
control fracture at mountain glaciers, and ocean melt matters at marine fronts.
Test any proposed control with time series and lag analysis against the others
rather than inferring it from coincidence.

---

**Next:** map strain-rate fields and crevasse layers in polar stereographic
(EPSG:3031 / EPSG:3413) or UTM with `geo-maps`, and feed damage or calving laws
into `ice-flow-modelling`.
