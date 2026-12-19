---
name: ice-sheet-data
description: >
  Find, download and prepare glaciological datasets for Antarctica,
  Greenland and mountain glaciers worldwide - bed topography and ice
  thickness (BedMachine), surface velocity (ITS_LIVE, MEaSUREs), surface
  elevation and change (REMA, ArcticDEM, ICESat-2 via icepyx or
  earthaccess), grounding lines and fronts, SAR and optical imagery,
  surface mass balance and ocean forcing. Use this skill before any
  quantitative glaciology analysis: NASA Earthdata login, versioning,
  polar stereographic reprojection, regridding with xarray/rioxarray and
  uncertainty layers.
license: Apache-2.0
metadata:
  display-name: Ice-sheet and glacier data
  adapted-from: scgpt (Claude Science bundled skill, Apache-2.0) - section layout and tone; domain content replaced
  verification: earthaccess (login, search_data, download, open) and icepyx (Query, avail_granules) call names checked in a test environment on 2026-12-19. Dataset short names and versions must be confirmed on provider landing pages at run time; this skill contains no download URLs.
  third_party:
    - kind: service
      name: NASA Earthdata / NSIDC DAAC
      info_url: https://nsidc.org/data
    - kind: software
      name: earthaccess
      license: MIT
      info_url: https://github.com/nsidc/earthaccess
    - kind: software
      name: icepyx
      license: BSD-3-Clause
      info_url: https://github.com/icesat2py/icepyx
---

# Ice-sheet and glacier data

## Prerequisites

| Requirement | Minimum |
| ----------- | ------- |
| Python      | 3.10+ with `earthaccess`, `icepyx`, `xarray`, `rioxarray`, `geopandas` |
| Account     | NASA Earthdata login for NSIDC data (the user signs in themselves) |
| Disk        | from MB (subsets) to TB (full mosaics and cubes) — subset first |

## How to run

### Logging in

```python
import earthaccess
earthaccess.login()     # prompts the user, or reads a .netrc they created
```

Never ask for or type the user's password; the prompt or `.netrc` is theirs.

### Searching and downloading

```python
res = earthaccess.search_data(short_name="ATL06",     # confirm short_name/version first
                              bounding_box=(-50, 68, -48, 70),
                              temporal=("2023-01-01", "2023-12-31"))
files = earthaccess.download(res[:5], "./data/atl06")

import icepyx as ipx
reg = ipx.Query("ATL06", [-50, 68, -48, 70], ["2023-01-01", "2023-03-31"])
reg.avail_granules()                                  # inspect before ordering
```

ITS_LIVE velocity cubes are Zarr on cloud storage: open lazily with
`xr.open_zarr` using the cube URL from the ITS_LIVE catalog or the `itslive`
package, and subset in space and time before computing.

### Core datasets (confirm current versions on landing pages)

| Need | Dataset | Access |
|---|---|---|
| Bed, thickness, surface, mask (Antarctica) | BedMachine Antarctica (Morlighem et al. 2020), NSIDC-0756 | earthaccess / NSIDC |
| Same (Greenland) | BedMachine Greenland (IDBMG4) | earthaccess / NSIDC |
| Mountain-glacier outlines and thickness | Randolph Glacier Inventory (RGI), consensus ice-thickness estimates (Farinotti et al. 2019), OGGM preprocessed directories | provider pages / OGGM |
| Surface velocity and time series | ITS_LIVE (NASA MEaSUREs) | `itslive`, ITS_LIVE portal / cloud cubes |
| Velocity mosaics, grounding lines | MEaSUREs InSAR velocity and grounding-line products | earthaccess |
| High-resolution DEMs | REMA (Antarctica), ArcticDEM | Polar Geospatial Center portals / STAC |
| Elevation change | ICESat-2 ATL06 (heights), ATL15 (gridded dh/dt) | `icepyx`, `earthaccess` |
| SAR / optical imagery | Sentinel-1, Sentinel-2, Landsat 8/9 | Copernicus Data Space, ASF, USGS, STAC catalogs |
| SMB / climate | RACMO, MAR, ERA5 | provider pages |
| Ocean | IBCSO / GEBCO bathymetry, CTD/Argo, ocean model products | provider pages |

### Preparing grids

Reproject and regrid with `rioxarray` (`.rio.reproject("EPSG:3031", resolution=...)`;
EPSG:3413 for Greenland, UTM for mountain glaciers) or `xesmf`, choosing
conservative or bilinear resampling deliberately. Align every grid to one template
(extent, resolution, CRS) before differencing. Flotation: H_f = −b ρw/ρi; height
above flotation h_af = s − (1 − ρi/ρw) H, with densities (e.g. ρi = 917,
ρw = 1027 kg m⁻³) and firn correction stated.

## Output format

A `datasets_used.csv` (name, version, DOI, short name, access date, subset), the
prepared grids as NetCDF or Cloud-Optimized GeoTIFF with CRS metadata, and
quick-look maps via `geo-maps`.

## Remote compute

Continental mosaics and multi-year velocity cubes are best processed next to the
data (cloud-hosted Zarr/COG) or on a cluster; subset locally only what the
analysis needs.

## Gotchas

- **Never construct dataset URLs.** Search with earthaccess/icepyx or take links
  from landing pages, and record DOI and version.
- **Versions matter.** Successive BedMachine and ITS_LIVE versions differ materially
  for fast-changing outlet glaciers; write version and access date into every output.
- **Keep the error and source layers** (e.g. BedMachine `errbed`, velocity error
  grids) and propagate or at least map them.
- **Polar-stereographic vx/vy are grid components**, not east/north.
- **ITS_LIVE image pairs** carry seasonal and pair-separation biases; weight by
  error and model seasonality before fitting trends.

## Troubleshooting

| Symptom | Fix |
|---|---|
| 401 / authentication errors on download | Earthdata login missing or expired; have the user run `earthaccess.login()` again. |
| Search returns nothing | Wrong `short_name` or version, or bounding box order; earthaccess expects (west, south, east, north). |
| Grids misaligned by half a pixel | Pixel-centre vs pixel-corner conventions; check transforms and align with one template grid. |

---

**Next:** compute strain rates and fracture metrics with
`crevasse-and-fracture-mapping`, or build model inputs for `ice-flow-modelling`.
