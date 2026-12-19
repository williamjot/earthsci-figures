---
name: plate-reconstruction
description: >
  Reconstruct plate positions, boundaries and kinematics through time with
  pyGPlates and GPlately (Mather et al. 2024, github.com/GPlates/gplately),
  using published plate models downloaded with plate-model-manager (e.g.
  Muller2019, Merdith2021). Use this skill to reconstruct samples,
  terranes or paleomagnetic sites to past positions, draw paleogeographic
  maps, tessellate subduction zones and ridges for convergence and
  spreading rates, or compare models and reference frames.
license: Apache-2.0
category: geomodels
metadata:
  display-name: Plate reconstruction (GPlately)
  adapted-from: borzoi (Claude Science bundled skill, Apache-2.0) - section layout and tone; domain content replaced
  verification: gplately 2.0.0 (PlateReconstruction, PlotTopologies, Points, Raster, tessellate_subduction_zones, tessellate_mid_ocean_ridges) and plate-model-manager 1.4.0 (PlateModelManager.get_model, PlateModel.get_rotation_model / get_topologies / get_static_polygons / get_layer) checked on 2026-12-19, including downloading Muller2019, reconstructing a point to 100 Ma and tessellating subduction zones at 10 Ma.
  third_party:
    - kind: software
      name: GPlately / pyGPlates
      provider: EarthByte group, University of Sydney
      license: GPL-2.0
      info_url: https://github.com/GPlates/gplately
    - kind: data
      name: EarthByte plate models (via plate-model-manager)
      provider: EarthByte and model authors
      info_url: https://github.com/GPlates/plate-model-manager
---

# Plate reconstruction — GPlately

## Prerequisites

| Requirement | Minimum | Recommended |
| ----------- | ------- | ----------- |
| Python      | 3.9+    | 3.11        |
| Packages    | `gplately` (pulls `pygplates`, `plate-model-manager`) | plus `cartopy` for maps |
| Disk        | ~100 MB per plate model | |
| Network     | to download a model once | |

## How to run

```python
import gplately
from plate_model_manager import PlateModelManager
pm = PlateModelManager()
model = pm.get_model("Muller2019", data_dir="plate-model-repo")   # downloads once
recon = gplately.PlateReconstruction(model.get_rotation_model(), model.get_topologies(),
                                     model.get_static_polygons())
gplot = gplately.PlotTopologies(recon, coastlines=model.get_layer("Coastlines"),
                                continents=model.get_layer("ContinentalPolygons"),
                                COBs=model.get_layer("COBs"), time=100)

pts = gplately.Points(recon, lons, lats)                # present-day coordinates
rlons, rlats = pts.reconstruct(100, return_array=True)  # positions at 100 Ma
sz = recon.tessellate_subduction_zones(10)              # per-segment kinematics at 10 Ma
```

Choose the model deliberately and record **name, version, citation** and the
**anchor plate / reference frame** (mantle, paleomagnetic, no-net-rotation).
plate-model-manager 1.4.0 lists, among others, muller2025, muller2022,
merdith2021, muller2019 and muller2016 (`pm.get_available_model_names()`); layer
names differ between models (`model.get_avail_layers()`). Use the regional
literature to decide which model fits the question — e.g. Gondwana assembly or
Rodinia break-up needs a Neoproterozoic model such as Merdith et al. 2021.

## Output format

`Points.reconstruct(..., return_array=True)` returns arrays of reconstructed
longitudes and latitudes. `tessellate_subduction_zones` returns a NumPy array, one
row per segment (location, convergence and trench velocities, obliquity, segment
length); the column order is in the docstring of your version — label columns
explicitly before analysis. Maps through `gplot.plot_coastlines(ax)`,
`plot_ridges_and_transforms`, `plot_trenches`, `plot_plate_motion_vectors` on a
cartopy axis (follow `geo-maps`).

## Remote compute

Not needed for points and single time steps. Time series over hundreds of Myr
with rasters are CPU- and disk-heavy: run them as background jobs and cache the
model directory.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Points reconstruct with the wrong plate or not at all | Static-polygon plate-ID assignment fails near boundaries or in deforming zones | Check assigned plate IDs, move points inside the polygon, or assign IDs explicitly |
| `KeyError` / missing layer | Layer names differ by model | List `model.get_avail_layers()` first |
| Logged error "Failed to import PyGMT" at import | Optional plotting backend missing | Harmless unless you use the PyGMT engine; default plotting uses cartopy |

A reconstruction is a model built from other data; using it as evidence for the
interpretation it encodes is circular. Uncertainties are rarely given, so compare
at least two models for key conclusions, and report paleolatitudes from the model
next to your own paleomagnetic data where available.

---

**Next**: map reconstructed samples with `geo-maps`, or use convergence rates as
boundary conditions in `geodynamic-modelling`.
