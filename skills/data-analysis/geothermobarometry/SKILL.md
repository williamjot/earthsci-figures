---
name: geothermobarometry
description: >
  Estimate pressure, temperature and melt water content from mineral and
  mineral-melt compositions with Thermobar (Wieser et al. 2022,
  github.com/PennyWieser/Thermobar) - clinopyroxene-only, cpx-liquid,
  cpx-opx, amphibole-only, feldspar-liquid and olivine-liquid
  thermometers, barometers and hygrometers - plus classic metamorphic and
  trace-element thermobarometers. Reach for this skill for magma storage
  depths, crystallization conditions or metamorphic peak estimates, with
  equilibrium tests, iterative P-T solutions and Monte Carlo error
  propagation. For full assemblage modelling route to phase-equilibria.
license: Apache-2.0
category: geomodels
metadata:
  display-name: Geothermobarometry (Thermobar)
  adapted-from: proteinmpnn (Claude Science bundled skill, Apache-2.0) - section layout and tone; domain content replaced
  verification: Thermobar 1.0.75 functions calculate_cpx_only_press_temp, calculate_cpx_liq_press_temp, calculate_cpx_opx_press_temp, calculate_amp_only_press_temp, calculate_fspar_liq_temp_hygr and import_excel checked in a test environment on 2026-12-19; a cpx-only Put2008 eq32b/eq32d call was run on a synthetic analysis.
  third_party:
    - kind: software
      name: Thermobar
      provider: P. Wieser and contributors
      license: MIT (with GUI use clause, see the package LICENSE)
      info_url: https://github.com/PennyWieser/Thermobar
---

# Geothermobarometry (Thermobar)

Thermobar collects most published mineral and mineral–melt
thermobarometers behind one Python API, with iterative P–T solvers and
equilibrium tests. The calibrations are empirical or semi-empirical with
**standard errors of estimate (SEE)** that are often as large as the signal:
cpx-based barometers carry roughly ±1.5–3 kbar, and amphibole-only barometry is
contested (Erdmann et al. 2014; Putirka 2016). Every number you report carries
the calibration name, its SEE, and whether the equilibrium test passed.

## Running it

```python
import pandas as pd, Thermobar as pt
data = pt.import_excel("analyses.xlsx", sheet_name="Sheet1")   # columns like SiO2_Cpx, SiO2_Liq ...
cpx, liq = data["Cpxs"], data["Liqs"]

# clinopyroxene-only
r1 = pt.calculate_cpx_only_press_temp(cpx_comps=cpx,
        equationP="P_Put2008_eq32b", equationT="T_Put2008_eq32d")

# clinopyroxene-liquid with iteration and equilibrium tests
r2 = pt.calculate_cpx_liq_press_temp(cpx_comps=cpx, liq_comps=liq,
        equationP="P_Put2008_eq30", equationT="T_Put2008_eq33", eq_tests=True)
```

Column naming follows Thermobar's `<oxide>_<Phase>` convention (`FeOt_Cpx`,
`Na2O_Liq`); `import_excel` maps the columns and fills missing oxides with zero —
check that those zeros are real. Pressures come back in **kbar** and temperatures
in **K**; convert to °C for reporting. Equation names must match Thermobar's lists
exactly: look them up in the docs rather than guessing.

Workflow: recalculate and filter analyses first (`mineral-formula-recalc`);
choose calibrations whose calibration dataset covers your composition, P, T and
H2O; test equilibrium; solve iteratively when P and T depend on each other;
Monte Carlo the analytical error and add the calibration SEE in quadrature;
report median ± 1σ per sample and per group. Convert to depth only with a stated
crustal density (1 kbar ≈ 3.7 km for ρ = 2750 kg m⁻³).

Metamorphic rocks: garnet–biotite Fe–Mg exchange, GASP, garnet–cpx/opx on rim–rim
pairs in textural contact; trace-element thermometers (Ti-in-zircon with stated
aTiO2 and aSiO2, Zr-in-rutile with its pressure dependence, Ti-in-quartz).
Multi-equilibrium (THERMOCALC avPT) or pseudosection isopleths
(`phase-equilibria`) are usually more robust than a single reaction.

## Pairs that fail the equilibrium test silently bias the result

Thermobar returns a P and T for every pair, in or out of equilibrium. Filter
before averaging: cpx–liquid Kd(Fe–Mg) = 0.28 ± 0.08 (Putirka 2008) and the
DiHd/EnFs/CaTs component tests (Mollo et al. 2013; Neave et al. 2019);
olivine–liquid Kd = 0.30 ± 0.03 (Roeder & Emslie 1970). Using the whole rock as
"liquid" for a crystal-rich sample needs the same test, not an assumption.

## Barometric spread within the SEE is not a storage-depth range

A histogram of cpx pressures spanning 4 kbar from a calibration with a 2-kbar SEE
is mostly calibration noise. Compare the spread with a synthetic dataset of
identical true P perturbed by the SEE before reading vertical magma plumbing into it.

## Errors worth recognizing

| You see | It means / do this |
|---|---|
| Temperatures ~273 too high in your table | Output is in K; subtract 273.15. |
| `NaN` for many rows | Missing required oxides for that equation (often Cr2O3, MnO, or a liquid H2O value); supply them or choose another calibration. |
| Pressures far outside the calibration range | Extrapolation: report as unreliable rather than as a result. |

---

**Next:** compare with `phase-equilibria` isopleths or `magma-modelling` best-fit
conditions, and plot P–T or P–depth KDEs with the SEE shown as a bar
(`geo-figure-style`).
