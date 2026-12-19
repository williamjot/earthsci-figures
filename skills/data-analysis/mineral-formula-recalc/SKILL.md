---
name: mineral-formula-recalc
description: >
  Recalculate mineral structural formulae from electron-microprobe, SEM-EDS
  or LA-ICP-MS oxide analyses (garnet, pyroxene, amphibole, feldspar, mica,
  olivine, spinel, chlorite, epidote), with Fe3+ estimated by charge balance
  (Droop 1987), site allocation, end-member fractions, quality filters and
  classification. Reach for this skill before thermobarometry or
  pseudosection comparison, to screen bad analyses, or to compute An, XMg,
  Mg#, Fo, Jd, Si apfu and garnet end-members. Ships a tested,
  self-contained Python helper for oxygen- and cation-normalized formulae.
license: Apache-2.0
category: geomodels
metadata:
  display-name: Mineral formula recalculation
  adapted-from: ligandmpnn (Claude Science bundled skill, Apache-2.0) - section layout and tone; domain content replaced
  verification: Helper tested on ideal pyrope, plagioclase An50 and andradite (Fe3+ by charge balance) on 2026-12-19.
---

# Mineral formula recalculation

Every mineral-scale interpretation — thermobarometry, isopleths, zoning
profiles, diffusion modelling — starts from structural formulae, and errors here
propagate silently. This skill makes the recalculation explicit, reproducible and
filtered: choose the normalization basis, estimate Fe³⁺ the same way for every
analysis, allocate cations to sites, and keep rejected points visible.

## Running it

```python
import numpy as np, pandas as pd

OX = {  # oxide: (molar mass, cations per oxide, oxygens per oxide, cation, charge)
 "SiO2":(60.0843,1,2,"Si",4), "TiO2":(79.8658,1,2,"Ti",4), "Al2O3":(101.9613,2,3,"Al",3),
 "Cr2O3":(151.9904,2,3,"Cr",3), "Fe2O3":(159.6882,2,3,"Fe3",3), "FeO":(71.8444,1,1,"Fe2",2),
 "MnO":(70.9374,1,1,"Mn",2), "MgO":(40.3044,1,1,"Mg",2), "CaO":(56.0774,1,1,"Ca",2),
 "NiO":(74.6928,1,1,"Ni",2), "Na2O":(61.9789,2,1,"Na",1), "K2O":(94.196,2,1,"K",1),
}

def formula(row, n_ox, n_cat=None):
    """Cations per formula unit on n_ox oxygens. If n_cat is given, split FeO
    into Fe2+/Fe3+ by charge balance (Droop 1987). Returns a pd.Series (apfu)."""
    mol = {o: row.get(o, 0.0)/OX[o][0] for o in OX if row.get(o, 0.0) > 0}
    cat = {OX[o][3]: mol[o]*OX[o][1] for o in mol}
    oxy = sum(mol[o]*OX[o][2] for o in mol)
    apfu = {c: v*n_ox/oxy for c, v in cat.items()}
    if n_cat is not None and apfu.get("Fe2", 0) > 0:
        s = sum(apfu.values())
        k = n_cat / s                         # cation-normalize
        apfu = {c: v*k for c, v in apfu.items()}
        fe3 = max(0.0, 2*n_ox*(1 - k))        # Droop: F = 2X(1 - T/S)
        fe3 = min(fe3, apfu["Fe2"])
        apfu["Fe3"] = apfu.get("Fe3", 0) + fe3
        apfu["Fe2"] -= fe3
    return pd.Series(apfu).fillna(0.0)

def garnet_endmembers(a):
    x = a.get("Fe2",0)+a.get("Mg",0)+a.get("Ca",0)+a.get("Mn",0)
    return pd.Series({"Alm":a.get("Fe2",0)/x, "Prp":a.get("Mg",0)/x,
                      "Grs":a.get("Ca",0)/x, "Sps":a.get("Mn",0)/x})
```

Self-test before real data, and show it: ideal pyrope (SiO2 44.71, Al2O3 25.29,
MgO 30.00 wt%) must give Si 3.000, Al 2.000, Mg 3.000 on 12 O; plagioclase An50
(SiO2 55.6, Al2O3 28.3, CaO 10.4, Na2O 5.7) must give Ca ≈ Na ≈ 0.50 on 8 O;
andradite entered as total FeO (SiO2 35.47, FeO 28.27, CaO 33.11) with 12 O /
8 cations must return Fe³⁺ = 2.00, Fe²⁺ = 0.

Normalization bases (state the one used):

| Mineral | Basis | Fe³⁺ estimate |
|---|---|---|
| Garnet | 12 O, 8 cations | Droop charge balance |
| Clinopyroxene / orthopyroxene | 6 O, 4 cations | Droop (sensitive to analytical error) |
| Olivine | 4 O, 3 cations | usually none |
| Feldspar | 8 O | none (Fe as Fe³⁺ if reported) |
| Spinel | 4 O, 3 cations | Droop charge balance |
| Biotite / muscovite | 11 O anhydrous (22 O for O20(OH)4) | none, or fixed ratio |
| Chlorite | 14 O anhydrous (28 O) | none, or fixed ratio |
| Epidote | 12.5 O | all Fe as Fe³⁺ |
| Amphibole | 23 O anhydrous with IMA 2012 schemes | from the schemes (Hawthorne et al. 2012; Locock 2014) |

Derived quantities: An = Ca/(Ca+Na+K); XMg = Mg/(Mg+Fe²⁺) (say whether Fe is
total or Fe²⁺); rock Mg# = molar MgO/(MgO+FeOt) × 100; Fo = Mg/(Mg+Fe); Jd per
Morimoto (1988). Classify pyroxenes (Morimoto 1988), amphiboles (Hawthorne et
al. 2012), micas (Rieder et al. 1998), feldspars (An–Ab–Or).

## Total FeO hides Fe³⁺ — and charge balance amplifies analytical error

Microprobes measure total Fe. Charge-balance Fe³⁺ is fine for garnet and spinel
but noisy for pyroxene, where a 1 % error in SiO2 moves Fe³⁺/ΣFe by tens of
percent. Report the method in every table, and do not interpret pyroxene Fe³⁺ from
charge balance as oxygen fugacity without independent constraints (Mössbauer,
XANES, flank method).

## Amphibole is not a one-liner

Amphibole site allocation depends on the normalization scheme (13eCNK, 15eNK,
etc.) and the estimated Fe³⁺ and OH; different schemes give different
classifications and different barometer inputs. Use the IMA 2012 procedure
(Locock 2014 workbook, or Thermobar's amphibole functions) and report the scheme.

## Filters — state the thresholds

- Oxide totals: EPMA anhydrous minerals 98.5–101.5 wt% (or the lab's window);
  hydrous minerals lower, consistently with their ideal H2O.
- Stoichiometry within ±1–2 % of ideal (garnet 7.92–8.08 cations / 12 O;
  plagioclase 4.95–5.05 / 8 O).
- Mixed analyses (K in plagioclase, Ca in biotite, Zr/P spikes) are dropped or
  flagged, never averaged in. SEM-EDS totals are normalized and hide problems; say so.
- Report n accepted / n total per mineral and sample; keep rejected points in the
  output with the reason.

## Errors worth recognizing

| You see | It means / do this |
|---|---|
| Garnet with Fe³⁺ > 0.3 apfu from charge balance | Usually analytical error or a mixed analysis; check totals and Si before believing it. |
| Feldspar cation sum ≈ 5.2 on 8 O | Overlap with a mafic phase or bad Na (migration under the beam); flag the point. |
| Ca ≈ Na ≈ 0 in "plagioclase" | Column names not matched (e.g. `Na2O ` with a trailing space); clean headers first. |

---

**Next:** hand accepted analyses to `geothermobarometry` or `phase-equilibria`
(isopleths), and plot zoning profiles with `geo-figure-style`.
