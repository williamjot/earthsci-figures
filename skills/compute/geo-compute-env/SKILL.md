---
name: geo-compute-env
description: Set up and check reproducible compute environments for geoscience work - a declarative conda spec for the Python geoscience stack (PyGMT/GMT, cartopy, xarray, rioxarray, geopandas, pyrolite, Thermobar, PetThermoTools, mplstereonet, ObsPy, GPlately/pyGPlates, earthaccess, icepyx, cmcrameri), R (IsoplotR, sf, terra) and Julia (MAGEMin_C, LaMEM) stacks, and container or cluster routes for ASPECT, PISM, Elmer/Ice, ISSM and Perple_X on laptops, SSH hosts and Slurm clusters. Covers environment shapes, building, databases and model files, validation with a smoke test, diagnosing failures and recording what was set up.
license: Apache-2.0
metadata:
  display-name: Geoscience compute environment
  adapted-from: compute-env-setup (Claude Science bundled skill, Apache-2.0) - section layout and tone; app-specific provider machinery removed, geoscience stack added
  verification: Package names checked on PyPI on 2026-12-19; Thermobar, PetThermoTools, pyrolite, mplstereonet, ObsPy, GPlately, earthaccess, icepyx and cmcrameri installed together with pip in a clean Python 3.11 environment on Windows. Conda-forge availability of each package should be confirmed when building.
---

# Setting up compute environments for geoscience

## Overview

What's invariant across every machine is what a job *needs*: a software stack
(specific package versions, sometimes with load-bearing install order), possibly
large reference files placed where the tool will find them (thermodynamic
databases, plate models, DEMs, velocity mosaics), and a resource shape. What varies
is how a given machine materializes those three things. This skill keeps one
declarative spec that says *what* the environment is, and treats *how it gets
built here* as something you work out once per machine. Most of the long tail is
diagnosing why the documented invocation fails even though every import succeeds.

**Before building anything:** check whether a suitable environment already exists
(`conda env list`, `module avail`, existing containers).

## Environment shapes

**Laptop or workstation (conda/mamba).** The default for analysis, maps, small
models and most of the Python stack. One `environment-geo.yml`, one smoke test.

**Direct SSH host (conda or venv).** You have a shell on the machine; build the same
spec there and run jobs with `conda run -n geo …`.

**Scheduler cluster (Slurm, PBS, LSF).** Shared filesystem, login node, compute
nodes via `sbatch`/`srun`, usually no root. Compiled codes (ASPECT, PISM, Elmer/Ice,
ISSM) come as `module load`, Spack builds or Apptainer containers
(`apptainer pull <name>.sif docker://<ref>`; build off-cluster if unprivileged
namespaces are disabled). Set `APPTAINER_CACHEDIR` / `APPTAINER_TMPDIR` to scratch.
Compute nodes often have **no internet**: pre-stage data from the login or
data-transfer node, and record scratch purge windows.

**Containers.** Docker images for laptops (e.g. `geodynamics/aspect`), the same
image converted to Apptainer on clusters.

The honest answer to "which shape should I use" is usually "the one this machine
already is."

## The declarative spec

`environment-geo.yml`:
```yaml
name: geo
channels: [conda-forge]
dependencies:
  - python=3.11
  - numpy
  - scipy
  - pandas
  - xarray
  - dask
  - netcdf4
  - zarr
  - rioxarray
  - geopandas
  - shapely
  - pyproj
  - cartopy
  - pygmt          # pulls GMT 6 from conda-forge
  - matplotlib
  - cmcrameri
  - obspy
  - gplately       # brings pygplates and plate-model-manager
  - earthaccess
  - icepyx
  - jupyterlab
  - pip
  - pip:
      - pyrolite
      - Thermobar
      - PetThermoTools
      - mplstereonet
      - itslive
```

R: `install.packages(c("IsoplotR", "sf", "terra", "ggplot2", "patchwork", "ggspatial", "compositions"))`.
Julia: `using Pkg; Pkg.add(["MAGEMin_C", "LaMEM", "GeophysicalModelGenerator", "CairoMakie"])`.

## Building

`conda env create -f environment-geo.yml` (or `mamba`). If the solve fails on one
package, move it to the `pip:` list rather than pinning half the stack. Compiled
codes:

| Code | Route |
|---|---|
| ASPECT | Docker `geodynamics/aspect` (check tag), Spack or cluster module |
| PISM | conda-forge `pism`, source build, or cluster module |
| Elmer/Ice | Elmer packages or containers |
| ISSM | source build (MATLAB or Python interface) |
| Perple_X | precompiled executables from the Perple_X site |
| icepack | install Firedrake with its installer, then icepack per its docs |

## Databases, models and large files

Thermodynamic databases (HP ds62/ds633 files for Perple_X, built into MAGEMin),
plate models (plate-model-manager downloads to a `data_dir` you choose), DEMs and
velocity mosaics: download once to a stable path, record versions, and point the
tools at that path. PetThermoTools needs alphaMELTS for Python on `sys.path` for
MELTS calculations — the import succeeds without it, the calculations do not.

## Validation

```python
import importlib
for m in ["xarray","rioxarray","geopandas","cartopy","pygmt","cmcrameri","obspy","gplately",
          "pygplates","earthaccess","icepyx","pyrolite","Thermobar","petthermotools","mplstereonet"]:
    try:
        mod = importlib.import_module(m); print(f"{m:15s} OK  {getattr(mod,'__version__','')}")
    except Exception as e:
        print(f"{m:15s} FAIL {type(e).__name__}: {e}")
import pygmt; pygmt.show_versions()        # confirms GMT is found
```

An import check is necessary, not sufficient: run one small real calculation per
tool you will use (a Thermobar cpx-only call, a stereonet, a GPlately point
reconstruction, one MAGEMin point).

## Diagnosing failures

| You see | It means / do this |
|---|---|
| `GMTCLibNotFoundError` from PyGMT | GMT library not found; install `pygmt` from conda-forge (brings GMT) rather than pip alone |
| GPlately logs "Failed to import PyGMT" | Optional backend missing; harmless unless you plot with the PyGMT engine |
| PetThermoTools imports but MELTS runs fail | alphaMELTS for Python not on `sys.path` |
| MELTS stops working after using MAGEMin models | `activate_petthermotools_env()` was run in the same session; use separate sessions |
| Solver hangs on conda | Use mamba/libmamba, or split the environment |

## Recording what's set up

Save `environment-geo.yml`, `conda env export --from-history`, the full
`conda env export`, and the smoke-test output next to results; list database,
plate-model and dataset versions separately — the environment does not capture them.

## Reference guides

Each tool's own installation page (PyGMT, cartopy, GPlately, MAGEMin, ASPECT, PISM,
Elmer/Ice, ISSM, icepack, Firedrake) is the authority; when this skill and a tool's
docs disagree, follow the docs and note the difference.
