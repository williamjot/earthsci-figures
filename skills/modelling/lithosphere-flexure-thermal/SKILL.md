---
name: lithosphere-flexure-thermal
description: >
  Analytical and simple numerical models of lithosphere thermal structure,
  strength and flexure (Turcotte & Schubert, Geodynamics). Use this skill
  when (1) computing steady-state or transient geotherms with radiogenic
  heating, plate cooling and ocean-floor subsidence, (2) building
  yield-strength envelopes from Byerlee friction and power-law creep, (3)
  modelling elastic flexure under topographic, sedimentary, volcanic or ice
  loads (effective elastic thickness, flexural wavelength, forebulge), or
  (4) making order-of-magnitude glacial isostatic adjustment estimates.
  Ships tested Python helpers.
license: Apache-2.0
category: geomodels
metadata:
  display-name: Lithosphere thermal structure and flexure
  adapted-from: fair-esm2 (Claude Science bundled skill, Apache-2.0) - section layout and tone; domain content replaced
  verification: Helpers tested on 2026-12-19 (flexural parameter for Te = 25 km, half-space temperature at the diffusion length, dry-olivine creep stress at 700 °C).
---

# Lithosphere thermal structure and flexure

First-order analytical models answer many questions before a full geodynamic
model is needed, and they provide initial conditions and sanity checks for the
ones that are. Standard reference: Turcotte & Schubert, *Geodynamics* (3rd ed.,
2014); give equation numbers when you use them.

## Prerequisites

| Requirement | Minimum |
| ----------- | ------- |
| Python      | 3.9+ with NumPy and SciPy |
| Compute     | a laptop |

## How to run

```python
import numpy as np
from scipy.special import erf
g = 9.81
def geotherm_exp(z, T0=10., q0=0.065, k=2.5, A0=1e-6, hr=10e3):
    qm = q0 - A0*hr
    return T0 + qm*z/k + A0*hr**2/k*(1 - np.exp(-z/hr))
def halfspace_T(z, age_s, T0=0., Tm=1350., kappa=1e-6):
    return T0 + (Tm - T0)*erf(z/(2*np.sqrt(kappa*age_s)))
def flexural_parameter(Te, E=70e9, nu=0.25, drho=3300-1000):
    D = E*Te**3/(12*(1-nu**2)); return (4*D/(drho*g))**0.25, D
def ductile_stress(T_C, edot=1e-15, A=1.1e5, n=3.5, Q=530e3):
    """Power-law creep stress (MPa), A in MPa^-n s^-1. Defaults: dry olivine
    dislocation creep, approx. Hirth & Kohlstedt (2003); check the table before use."""
    return (edot/A)**(1/n)*np.exp(Q/(n*8.314*(T_C+273.15)))
```

Check before use, and show it: `flexural_parameter(25e3)` gives α ≈ 64 km;
`ductile_stress(700)` ≈ 250 MPa; `halfspace_T` at z = 2√(κt) returns
T0 + 0.843 (Tm − T0).

### Geotherms

Steady state, constant k, surface heat flow q0, uniform heat production A:
T(z) = T0 + (q0/k) z − (A/(2k)) z². Exponentially decreasing heat production
A(z) = A0 exp(−z/hr): T(z) = T0 + qm z/k + (A0 hr²/k)(1 − exp(−z/hr)), with
qm = q0 − A0 hr. Oceanic lithosphere: half-space cooling
T = T0 + (Tm − T0) erf(z / (2√(κt))); ridge-relative depth
w ≈ 2 ρm α (Tm − T0) √(κt/π) / (ρm − ρw); plate model beyond ~70 Ma
(Parsons & Sclater 1977; Stein & Stein 1992).

### Strength envelopes

Brittle: Byerlee friction, Δσ ≈ β ρ g z (1 − λ), with β depending on fault type
(derive it for μ ≈ 0.6–0.85 rather than quote) and pore-fluid factor λ. Ductile:
Δσ = (ε̇ / A)^(1/n) exp(E / (n R T)) along the geotherm with laboratory flow laws.
Envelope = min(brittle, ductile) at each depth; integrated strength = ∫Δσ dz.
State the strain rate (1e−15 s⁻¹ is typical) and the flow-law table used.

### Flexure

D = E Te³ / (12 (1 − ν²)); α = [4D / (Δρ g)]^(1/4). Line load on a continuous
plate: w(x) = w0 exp(−x/α)(cos(x/α) + sin(x/α)); broken plate:
w(x) = w0 exp(−x/α) cos(x/α). Forebulge at x = πα (continuous) or 3πα/4 (broken).
Δρ = ρm − ρinfill (sediment, water, air or ice).

### Glacial isostatic adjustment (order of magnitude)

Isostatic depression ≈ H ρi / ρm (≈ 0.3 H); relaxation time over a viscous
half-space τ = 4π η / (ρm g λ) for load wavelength λ. Real GIA — especially where
the upper mantle has low viscosity, as in parts of West Antarctica, Patagonia,
Alaska or Iceland — needs full models; use these formulas for scale and compare
with published uplift rates.

## Models

Flow-law parameters come from laboratory compilations (e.g. Hirth & Kohlstedt 2003
for olivine; Rybacki & Dresen for feldspar; Gleason & Tullis 1995 or Hirth et al.
2001 for quartz). Te is an effective parameter, not a physical layer: report how it
was estimated (forward profile fitting, admittance or coherence) and its trade-off
with the load.

## Output format

Depth profiles (T, Δσ) and deflection curves as CSV with units in the header;
figures with depth increasing downward; a parameter table with sources.

## Remote compute

Not needed: everything here runs in seconds locally.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Ductile stress absurdly high or low (10⁴ MPa or 10⁻³ MPa) | A in the wrong units (Pa⁻ⁿ vs MPa⁻ⁿ s⁻¹) or Q in kJ instead of J | Convert A and Q consistently and recheck against the source table |
| Geotherm exceeds mantle solidus in the crust | Heat production or q0 too high for the layer thickness | Check A0, hr and q0 against regional data |
| Flexural wavelength off by ~1.8× | Δρ uses mantle–air instead of mantle–infill (or vice versa) | Set Δρ to the actual infill |

---

**Next:** use the geotherm and strength profile as initial conditions in
`geodynamic-modelling`, or compare Te and heat flow with compilations from
`geo-data-sources`.
