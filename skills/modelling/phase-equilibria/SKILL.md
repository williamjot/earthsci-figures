---
name: phase-equilibria
description: >
  Forward-model rock phase equilibria with MAGEMin (MAGEMin_C, Julia;
  github.com/ComputationalThermodynamics/MAGEMin_C.jl) and Perple_X
  (Connolly 2005, perplex.ethz.ch), with notes on THERMOCALC and
  Theriak-Domino. Reach for this skill to compute a P-T pseudosection or
  isochemical phase diagram for a metapelite, metabasite, granite or
  peridotite bulk composition, to read mineral-mode and composition
  isopleths against observed assemblages, or to extract density and seismic
  properties along a P-T path. For single-mineral thermobarometry route to
  geothermobarometry; for magma fractionation paths route to magma-modelling.
license: Apache-2.0
category: geomodels
metadata:
  display-name: Phase equilibria (MAGEMin / Perple_X)
  adapted-from: alphafold2 (Claude Science bundled skill, Apache-2.0) - section layout and tone; domain content replaced
  verification: MAGEMin_C call names (Initialize_MAGEMin, single_point_minimization, multi_point_minimization, Finalize_MAGEMin) are from the project README and were not executed here; Perple_X program names are stable. Check both against the installed versions.
  third_party:
    - kind: software
      name: MAGEMin
      provider: Riel et al. 2022 (ETH Zurich / JGU Mainz)
      license: GPL-3.0
      info_url: https://github.com/ComputationalThermodynamics/MAGEMin
    - kind: software
      name: Perple_X
      provider: J.A.D. Connolly, ETH Zurich
      info_url: https://www.perplex.ethz.ch
---

# Phase equilibria (MAGEMin / Perple_X)

This skill computes pseudosections — the forward model of petrology: given a
bulk composition, a thermodynamic database and a set of solution models, which
assemblage is stable at each P–T, in what proportions and compositions. MAGEMin
is the fast default (parallel Gibbs-energy minimization on the Holland & Powell
databases: igneous `ig`, metapelite `mp`, metabasite `mb`, ultramafic `um`, and
others); Perple_X is the general tool for unusual systems, mantle mineral
physics (Stixrude databases) and T–X or P–X sections; THERMOCALC remains the
reference for publication line diagrams but is interactive, so advise on it
rather than automate it. A pseudosection is only as good as three choices you
must always report: **bulk composition** (and how it was obtained),
**database + solution-model set**, and **chemical system** (how Fe³⁺, H2O and O
are treated).

## Running it

```julia
using MAGEMin_C                      # ] add MAGEMin_C
data    = Initialize_MAGEMin("mp", verbose=false)   # "ig","mp","mb","um",... database
Xoxides = ["SiO2","Al2O3","CaO","MgO","FeO","K2O","Na2O","TiO2","O","MnO","H2O"]
X       = [64.6, 17.9, 0.9, 2.2, 6.0, 4.0, 1.3, 0.8, 0.4, 0.1, 6.0]   # wt%, example only
P, T    = 6.0, 650.0                 # kbar, °C  (MAGEMin uses kbar)
out = single_point_minimization(P, T, data; X=X, Xoxides=Xoxides, sys_in="wt")
println(out.ph, " ", out.ph_frac)    # stable phases and their fractions
Finalize_MAGEMin(data)
```

For a grid, use `multi_point_minimization` (parallel) and store phases,
fractions, compositions and density per point. Label each point by its
assemblage, draw field boundaries where the label changes, and refine the grid
along boundaries where fields are thin. MAGEMin returns a status per point;
report the failure fraction.

Perple_X runs as a chain of interactive programs — keep the answer file so the
run is reproducible: `build` (data file such as `hp62ver.dat` / `hp633ver.dat`,
components, saturated phases, section axes, solution models from
`solution_model.dat`, excluded phases) → `vertex` (computes) → `pssect` (plots)
→ `werami` (modes, isopleths, density, Vp/Vs).

Before computing, fix the inputs and save them as a table: the bulk composition
converted to the model system (P2O5 removed with an apatite correction on CaO,
Fe2O3/FeO measured or set through O, H2O saturated / LOI / a T–X(H2O) section),
the observed assemblage, and the key measured mineral compositions (garnet
XMg and XCa, plagioclase An, Si in phengite) ready to compare with isopleths.

## Fe³⁺ and H2O move fields by kilobars — show the sensitivity

The oxidation state and water content are usually the least constrained inputs
and the most influential. A pseudosection presented at one arbitrary O and H2O
value hides that. Run at least one sensitivity pair (e.g. O ± 50 %, or a
T–X(H2O) section at the inferred pressure) and say how far the field of
interest moves.

## The observed field is a test, not a confirmation

Mark where the observed assemblage is stable, then overlay isopleths of the
measured compositions; the P–T estimate is where the isopleths intersect
*inside* that field. If they do not intersect there, report it — disequilibrium,
a wrong effective bulk composition (garnet cores fractionate it; melt loss
changes it), or open-system behaviour are findings, not nuisances. Propagate
bulk-composition uncertainty by Monte Carlo on X (a few hundred points around the
solution) and quote the spread; cite published database uncertainties rather than
inventing a number for a specific case.

## Errors worth recognizing

| You see | It means / do this |
|---|---|
| P–T solution off by ~10× in pressure | Units: MAGEMin takes kbar, Perple_X usually bar. Label every axis with its unit. |
| Large patches of failed points in MAGEMin | Bulk composition outside the database's system (missing oxides, zero H2O with hydrous phases) or extreme P–T; check inputs and narrow the window. |
| A phase you see in thin section never appears | It was excluded in `build`, its solution model is missing from the set, or the bulk composition lacks a component (e.g. MnO for garnet at low T). List exclusions and why. |
| Isopleths never cross inside the observed field | Not a bug: report it and test effective bulk composition and Fe³⁺/H2O before trusting any P–T value. |

---

**Next:** compare the result with conventional estimates from
`geothermobarometry`, and plot the pseudosection with `geo-figure-style`
(field labels and isopleths in grey, observed field highlighted, database
named in the caption).
