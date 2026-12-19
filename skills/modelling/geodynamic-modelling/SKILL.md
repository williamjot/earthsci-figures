---
name: geodynamic-modelling
description: >
  Set up, run, check and interpret numerical geodynamic models of mantle
  convection, subduction, rifting, collision, lithosphere deformation and
  magma or fluid transport with ASPECT (geodynamics.org/aspect), LaMEM
  (LaMEM.jl), Underworld3 or simple Python finite-difference codes. Use
  this skill when (1) choosing the minimum model for a question, (2) writing
  an input file with explicit rheology, boundary and initial conditions,
  (3) computing nondimensional numbers (Rayleigh, Peclet, Argand), (4)
  running resolution, convergence and benchmark tests, or (5) judging a
  published model's reproducibility.
license: Apache-2.0
category: geomodels
requirements: [hpc-optional]
metadata:
  display-name: Geodynamic modelling (ASPECT / LaMEM / Underworld3)
  adapted-from: evo2 (Claude Science bundled skill, Apache-2.0) - section layout and tone; domain content replaced
  verification: Install routes (ASPECT docker image geodynamics/aspect, LaMEM.jl via Julia Pkg, Underworld3 via conda or source) were not executed; check each project's current documentation. underworld3 is not on PyPI.
  third_party:
    - kind: software
      name: ASPECT
      provider: Computational Infrastructure for Geodynamics
      license: GPL-2.0-or-later
      info_url: https://geodynamics.org/software/aspect
    - kind: software
      name: LaMEM
      provider: JGU Mainz
      info_url: https://github.com/JuliaGeodynamics/LaMEM.jl
    - kind: software
      name: Underworld3
      provider: Underworld team
      info_url: https://github.com/underworldcode/underworld3
---

# Geodynamic modelling — ASPECT / LaMEM / Underworld3

A geodynamic model is an experiment whose result depends on choices the reader
cannot see unless they are written down: equations, rheology, boundary and
initial conditions, resolution and solver tolerances. Write the question as one
sentence — "does a weak lower crust allow channel flow beneath the plateau at
30 mm/yr convergence?" — and build the **minimum** model that answers it (2-D vs
3-D, Cartesian vs spherical, instantaneous vs time-dependent, free surface or not).
A parameter sweep of a simple model usually teaches more than one huge run.

## Prerequisites

| Requirement | Minimum | Recommended |
| ----------- | ------- | ----------- |
| Cores       | 4 (2-D tests) | 64–1000+ (3-D, cluster) |
| RAM         | 8 GB    | 2–4 GB per core |
| MPI         | any MPI for ASPECT/LaMEM | cluster MPI with a job scheduler |
| Disk        | 10 GB   | 100 GB+ per 3-D run (VTU/HDF5 output) |

## How to run

### Installation

- **ASPECT**: Docker image `geodynamics/aspect` for laptops; Spack or a cluster
  module for production. Inputs are plain-text `.prm` parameter files — keep them
  under version control.
- **LaMEM**: `] add LaMEM` in Julia (pre-built binaries via LaMEM.jl), with
  `GeophysicalModelGenerator.jl` to build 3-D setups.
- **Underworld3**: install per its documentation (conda/PETSc stack, or source).
- **Own code**: NumPy/Numba or Julia `ParallelStencil` for 1-D/2-D teaching and
  scaling checks — always benchmark.

### Setting up a model

Fix and tabulate:
- **Nondimensional numbers** before running: Ra = ρ0 g α ΔT h³ / (κ η) (mantle
  ~10⁶–10⁸); Pe = v L / κ; an Argand-type ratio of buoyancy to strength for
  orogens; Maxwell time τ = η / G vs model time (does elasticity matter?).
- **Rheology** with parameters and sources: dislocation/diffusion creep
  ε̇ = A σ^n d^(−p) fH2O^r exp(−(E + PV)/RT) (e.g. wet/dry olivine, Hirth &
  Kohlstedt 2003; quartzite; plagioclase; diabase — watch the units of A);
  Drucker–Prager plasticity with cohesion, friction angle and strain weakening
  (from–to values and strain interval); elasticity when loading times are short;
  viscosity cut-offs as numerical choices.
- **Boundary and initial conditions**: free-slip, no-slip, prescribed velocity,
  open/traction boundaries, free surface with stabilization; thermal conditions
  (fixed T or flux; initial geotherm from `lithosphere-flexure-thermal`); seeds for
  localization (weak zone, thermal anomaly, noise) with size and amplitude.

### Parameter sweeps

Vary one or two controlling parameters across their plausible range (e.g. lower-
crust viscosity × convergence rate) rather than tuning one run to look like
nature. Report the sweep design and which outcomes are robust across it.

## Codes

| Code | Method | Good for |
|---|---|---|
| ASPECT | FEM, adaptive mesh (deal.II) | Mantle convection, subduction, spherical shells, community benchmarks |
| LaMEM | Staggered FD, marker-in-cell, visco-elasto-plastic | Lithosphere-scale 3-D rifts, collision, magmatic systems |
| Underworld3 | FEM + particles, Python (PETSc) | Scripted experiments, coupled problems, teaching |
| Own FD code | Simple Stokes/heat | Toy problems and scaling checks |

For thermal-only or flexure questions use `lithosphere-flexure-thermal`; for ice,
`ice-flow-modelling`.

## Output format

VTU/PVTU (ASPECT, LaMEM), HDF5/XDMF, or NetCDF; statistics files with time series
(Nusselt number, RMS velocity, topography). Postprocess with PyVista/ParaView or
xarray. Plot viscosity on a log scale with perceptually uniform colour maps
(cmcrameri `batlow`, `roma`, `vik`) and mark material boundaries.

## Decision tree

- One Stokes solve answers it (instantaneous stress/flow for a given structure)? → instantaneous model.
- Evolution matters (slab rollback, rift migration)? → time-dependent, free surface if topography is an observable.
- 3-D effects central (slab edges, oblique rifting)? → 3-D, otherwise 2-D first.
- Need a quick order of magnitude? → analytical estimate in `lithosphere-flexure-thermal` before any code.

## Remote compute

Production 2-D sweeps and all 3-D runs belong on a cluster. Use your
environment's remote-compute route (in Claude Science, the bundled
`remote-compute-ssh` skill for SSH/Slurm hosts), copy the parameter file and code
version with the job, and bring back statistics and selected snapshots rather than
every output step.

## Typical performance

Order of magnitude only (hardware-dependent): a 2-D thermo-mechanical model at
~10⁵–10⁶ elements runs in hours on tens of cores; 3-D lithosphere-scale models at
10⁷–10⁸ unknowns need hundreds to thousands of cores for days. Do a short test run
and extrapolate before submitting a campaign.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Nonlinear solver does not converge | Extreme viscosity contrasts, plasticity without regularization | Raise minimum viscosity, add viscoplastic regularization, reduce time step; report nonconverged steps |
| Result changes with resolution | Not converged in space | Refine until the key metric changes less than your tolerance; report the test |
| Sloshing / drunken-sailor instability at the free surface | Free surface without stabilization | Enable free-surface stabilization or reduce the time step |
| Localization only where the seed is | Seed dominates the physics | Test seed size/amplitude and random noise; report sensitivity |

---

**Next:** compare model observables (topography, stress, timing) with data from
`geo-data-sources` and `seismotectonics`, and report the full checklist:
equations, geometry and resolution, material table with sources, boundary and
initial conditions, seeds, solver settings, benchmark and resolution tests, sweep
design, and code version.
