---
name: magma-modelling
description: >
  Model magma crystallization, melting and decompression paths with
  MELTS-family thermodynamics through PetThermoTools (Gleeson et al.,
  github.com/gleesonm1/PetThermoTools; MELTS v1.0.2 / v1.2.0 / pMELTS via
  alphaMELTS for Python) or MAGEMin igneous models. Reach for this skill to
  test magma storage pressure, water content and oxygen fugacity against a
  liquid line of descent and observed mineral compositions, to run isobaric
  or polybaric fractional crystallization, isothermal decompression or
  liquidus searches, and to add trace-element fractionation, AFC or partial
  melting models.
license: Apache-2.0
category: geomodels
metadata:
  display-name: Magma modelling (PetThermoTools / MELTS)
  adapted-from: boltz (Claude Science bundled skill, Apache-2.0) - section layout and tone; domain content replaced
  verification: PetThermoTools 1.3.12 signatures of isobaric_crystallisation, polybaric_crystallisation_path, isothermal_decompression and findLiq_multi checked in a test environment on 2026-12-19 (import name petthermotools). MELTS calculations need the alphaMELTS-for-Python files and were not run.
  third_party:
    - kind: software
      name: PetThermoTools
      provider: M. Gleeson and contributors
      info_url: https://github.com/gleesonm1/PetThermoTools
    - kind: software
      name: alphaMELTS for Python / MELTS
      provider: P. Antoshechkina, P. Asimow, M. Ghiorso
      info_url: https://magmasource.caltech.edu/alphamelts/
---

# Magma modelling (PetThermoTools / MELTS)

PetThermoTools wraps MELTS (rhyolite-MELTS v1.0.2 for silicic and
fluid-saturated systems, v1.2.0 for mixed H2O–CO2 fluids, pMELTS for mantle
melting) and MAGEMin igneous models behind one Python API, so a crystallization
path or a grid of paths is one call. Frame every run as a test with a pass/fail
criterion — "fractional crystallization of basalt X at 2 kbar, 2 wt% H2O,
FMQ+1 reproduces the andesite–dacite trend and An70–50 plagioclase" — not as an
illustration.

## Running it

```python
import petthermotools as ptt
# alphaMELTS for Python must be on sys.path, e.g. sys.path.append("/path/to/alphaMELTS_4_python")
bulk = {"SiO2_Liq": 50.5, "TiO2_Liq": 1.2, "Al2O3_Liq": 16.0, "FeOt_Liq": 9.5, "MnO_Liq": 0.17,
        "MgO_Liq": 7.5, "CaO_Liq": 10.5, "Na2O_Liq": 2.9, "K2O_Liq": 0.6, "P2O5_Liq": 0.2,
        "H2O_Liq": 2.0, "CO2_Liq": 0.0, "Fe3Fet_Liq": 0.15}           # example only

res = ptt.isobaric_crystallisation(Model="MELTSv1.0.2", bulk=bulk, find_liquidus=True,
        P_bar=2000, T_end_C=900, dt_C=2, Frac_solid=True, fO2_buffer="FMQ", fO2_offset=1)
```

Other entry points: `polybaric_crystallisation_path` (P path),
`isothermal_decompression`, `findLiq_multi` (liquidus). Pass arrays of P, H2O
or fO2 offsets to run grids; results come back as dicts of DataFrames per run
(liquid, each mineral, bulk) — inspect the keys before plotting.

Fix and report: starting composition (which sample and why it is primitive
enough), P or P path, T range and step, H2O and CO2, fO2 (buffer + offset or
Fe³⁺/ΣFe), fractional vs equilibrium, suppressed phases, and the model version.

Compare with data on several axes at once: model liquid vs whole-rock or glass
in Harker diagrams (MgO as x for mafic suites), model plagioclase An, olivine Fo
and cpx Mg# vs measured ranges (`mineral-formula-recalc`), phase-in order and
temperatures vs petrography. For a grid, map the misfit over P × H2O × fO2 and
report the best-fit region and how flat the misfit surface is.

## Trace elements

Outside MELTS: Rayleigh fractionation C_L/C_0 = F^(D−1); equilibrium
crystallization C_L/C_0 = 1 / (D + F(1 − D)); AFC (DePaolo 1981) with r =
assimilation/crystallization rate; batch and fractional melting (Shaw 1970).
Take partition coefficients from a stated compilation or lattice-strain models
(Blundy & Wood 1994) with their P–T–composition dependence.

## Fe³⁺/ΣFe and H2O set the phase-in temperatures — test them

Plagioclase and magnetite saturation shift by tens of degrees with water and
oxidation state; a single run at guessed values can "fit" for the wrong reason.
Bracket both and show which conclusions survive.

## MELTS and MAGEMin do not share a session on Windows

After `ptt.activate_petthermotools_env()` (needed for the MAGEMin models through
Julia), MELTS models can no longer run in that session — the package warns about
it. Run MELTS and MAGEMin calculations in separate notebooks or processes.

## Errors worth recognizing

| You see | It means / do this |
|---|---|
| Import works but every calculation fails | alphaMELTS for Python is not on `sys.path`; add its folder before the run. |
| Amphibole- or biotite-dominated suite poorly reproduced | MELTS is weakly calibrated for these hydrous phases; say so and lean on mineral-chemistry constraints or MAGEMin igneous models. |
| Liquidus search returns no value | Composition or conditions outside the model's range (e.g. very high CO2); relax conditions or check the bulk keys (`_Liq` suffixes). |

---

**Next:** take the best-fit storage conditions to `geothermobarometry` for an
independent check, and plot liquid lines of descent with `geo-figure-style`.
