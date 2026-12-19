---
name: ice-flow-modelling
description: >
  Ice-flow modelling of glaciers, ice streams, ice shelves and ice sheets
  with PISM, Elmer/Ice, ISSM, icepack (Firedrake) or Ua - Glen flow law,
  shallow-ice (SIA), shallow-shelf (SSA), hybrid and full-Stokes
  approximations, basal sliding laws, inversions for basal friction and
  stiffness, grounding-line physics and calving. Use this skill when
  choosing a model and approximation, writing a setup, checking numerics,
  or critically reading published glacier and ice-sheet projections.
license: Apache-2.0
category: geomodels
requirements: [hpc-optional]
metadata:
  display-name: Ice-flow modelling (PISM / Elmer/Ice / ISSM / icepack)
  adapted-from: openfold3 (Claude Science bundled skill, Apache-2.0) - section layout and tone; domain content replaced
  verification: Executable names and install routes (PISM binary pism in recent releases vs pismr in older ones, Elmer/Ice, ISSM, icepack via Firedrake) were not executed; check each project's documentation before writing commands.
  third_party:
    - kind: software
      name: PISM
      provider: University of Alaska Fairbanks / PIK
      license: GPL-3.0
      info_url: https://www.pism.io
    - kind: software
      name: Elmer/Ice
      provider: CSC and Elmer/Ice community
      info_url: https://elmerice.elmerfem.org
    - kind: software
      name: ISSM
      provider: NASA JPL / UC Irvine
      info_url: https://issm.jpl.nasa.gov
    - kind: software
      name: icepack
      provider: icepack developers
      info_url: https://icepack.github.io
---

# Ice-flow modelling

## Prerequisites

| Requirement | Minimum | Recommended |
| ----------- | ------- | ----------- |
| Cores       | 1–4 (flowline, small SSA) | 32–1000+ (basin and ice-sheet scale) |
| RAM         | 8 GB    | 2–4 GB per core |
| Input data  | bed, thickness, surface, velocity, SMB (see `ice-sheet-data`) | plus basal melt, geothermal flux, ocean forcing |
| Software    | one of PISM, Elmer/Ice, ISSM, icepack, Úa | cluster build for production |

## How to run

### Installation

- **PISM**: conda-forge package or source build; command-line driven, NetCDF in and
  out (binary `pism` in recent releases, `pismr` in older ones).
- **Elmer/Ice**: Elmer packages or containers; `.sif` solver input files.
- **ISSM**: source build with MATLAB or Python interface; inversions and UQ built in.
- **icepack**: install Firedrake with its own installer, then icepack per its docs.
- **Úa**: MATLAB.

### Input data

Bed and thickness (BedMachine), surface velocity (ITS_LIVE / MEaSUREs), surface
mass balance (regional climate models such as RACMO or MAR), basal melt (ocean
model or parameterization) and geothermal flux — record every version
(`ice-sheet-data`).

### Running

1. **Mesh** refined by velocity gradient and near the grounding line; report
   minimum and maximum element size.
2. **Inversion** (snapshot) for basal friction C(x) and/or rate factor or damage,
   minimizing velocity misfit + Tikhonov regularization; choose the weight with an
   L-curve and show it.
3. **Relaxation** to remove flux-divergence noise; state its length.
4. **Forward runs** under forcing scenarios, as ensembles over sliding law, n, melt
   parameterization and calving law.

## Physics choices

- **Glen's flow law** ε̇_ij = A(T) τ_e^(n−1) τ_ij, n ≈ 3 (n = 4 is argued in recent
  work); A(T) Arrhenius (Cuffey & Paterson 2010: A ≈ 2.4 × 10⁻²⁴ Pa⁻³ s⁻¹ at 0 °C),
  enhancement factor E for fabric and impurities.
- **SIA** flux q = −(2A/(n+2)) (ρ g)^n H^(n+2) |∇s|^(n−1) ∇s — fails at divides,
  margins, streams and shelves. **SSA** for shelves and fast streams. **Hybrid,
  higher-order, full Stokes** where grounding lines and 3-D flow matter.
- **Sliding laws**: Weertman τ_b = C |u_b|^(m−1) u_b; Coulomb-limited (Schoof
  2005; Tsai et al. 2015); regularized Coulomb (Joughin et al. 2019; Zoet &
  Iverson 2020). The law chosen controls retreat rates — always state it.
- **Grounding line**: flotation H > (ρw/ρi)(−b); sub-km resolution or a sub-grid
  scheme. **Calving and damage**: von Mises, crevasse-depth or eigencalving laws;
  continuum damage (see `crevasse-and-fracture-mapping`).

## Key parameters

| Parameter | Typical | Why it matters |
| ---- | ------- | ----------- |
| n (Glen exponent) | 3 (test 4) | Nonlinearity of stress response |
| A(T) or ice temperature | from thermomechanical model or prescribed | Stiffness; trades off with damage in inversions |
| Sliding exponent m / Coulomb parameters | m = 1/3, or regularized Coulomb | Controls speed-up and retreat |
| Grounding-line resolution | ≤ 1 km (or sub-grid scheme) | Retreat rates converge only when resolved |
| Regularization weight | from L-curve | Over/under-fitting of inverted friction |

## Output format

NetCDF time series of thickness, velocity, grounding-line position, ice flux across
a gate, and volume above flotation; convert to sea-level equivalent with the
conversion stated (362.5 Gt ≈ 1 mm global mean sea level).

## What good output looks like

- Inverted velocity misfit comparable to observation errors, without
  speckled friction fields.
- Benchmark reproduced for the code path and resolution used (MISMIP, MISMIP3d,
  MISMIP+, ISMIP-HOM).
- Grounding-line retreat rate changes little when the resolution is halved.
- Mass conserved: dH/dt matches SMB − melt − ∇·q.

## Verify

Resolution test at the grounding line; time-step (CFL) and solver convergence;
mass-conservation check; sensitivity to the regularization weight; comparison of
the first modelled decades with observed retreat and acceleration before trusting
century-scale numbers.

---

## Troubleshooting

| Symptom | Cause | Fix |
| ----- | ----- | --- |
| Grounding line jumps or stalls with resolution | Unresolved grounding zone | Refine to sub-km or use a sub-grid melt/friction scheme; report the test |
| Spiky inverted friction | Regularization too weak | Increase the weight along the L-curve |
| Velocity "too good" everywhere after inversion | Friction absorbs all model errors (rheology, thickness) | Invert for stiffness/damage too, or accept and state the limitation |
| Model drifts strongly in relaxation | Thickness–velocity inconsistency (flux divergence) | Relax longer or adjust thickness within its errors; report the drift |

When reading published projections, ask: which sliding law and n, how melt was
applied (and in partially floating cells), which calving law and damage treatment,
grounding-line resolution, whether friction was allowed to evolve, and whether
the result is an ensemble.
