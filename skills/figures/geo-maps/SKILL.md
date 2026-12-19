---
name: geo-maps
description: "Publication-grade map and cross-section rules for geological, tectonic, geophysical, glaciological and polar maps - not every quick look. Producing a map that ships (report, paper, export, kept artifact)? Load this skill first. The skill is a checklist, not a house look: map fidelity (every layer sourced and versioned, projection suited to the measurement), label economy, projections and frames (UTM, Lambert, polar stereographic EPSG 3031 and 3413), color (perceptually uniform cmcrameri maps, semantic zero), typography, map-family guidance (relief, geological units, vectors, velocity and strain fields, sections), layout with insets, scale bars and north arrows, and a render-then-verify QA loop. Uses PyGMT, cartopy, rioxarray and geopandas (or R sf/terra). For non-map plots load `geo-figure-style`."
license: Apache-2.0
metadata:
  display-name: Geoscience maps
  adapted-from: figure-style (Claude Science bundled skill, Apache-2.0) - section layout and rule style; map content added
  verification: PyGMT method names (Figure.grdimage, coast, plot, colorbar, basemap, inset; datasets.load_earth_relief) and cmcrameri import are from current documentation; cmcrameri was imported in a test environment on 2026-12-19, PyGMT and cartopy plotting were not executed here.
---


# Publication-Grade Map Rules

*A checklist for correct, legible, internally-consistent maps and sections. This
skill does not impose a house style — projection, frame, font and palette are
parameters chosen for the question.*

## §0 Scope

This skill is for **final-deliverable maps** — those shipping in a report, paper,
or export, or saved as an artifact the user will keep — not for quick looks. §1,
§3, §8 and §9 are **correctness**; §2 and §4–§7 are **guidance** that a deliberate
alternative can override (rules stating a perceptual or geometric invariant —
semantic-zero centring, equal-area for area comparisons — still bind).
`geo-figure-style` covers non-map panels.

---

## §1 Map fidelity

**1.1 Every layer has a source and version** written into the caption or a
`*_sources.txt` next to the figure (e.g. "ETOPO 2022 15″; BedMachine Antarctica
v3; ITS_LIVE annual mosaic 2020").

**1.2 One purpose sentence.** Write what the reader must see ("crevasse fields
align with the shear margin and moved upstream between two dates") and remove
layers that do not serve it.

**1.3 Measured vs interpreted.** Mapped contacts, faults and fronts are drawn
differently when observed, inferred or concealed (solid / dashed / dotted), as in
geological map convention, and interpreted fields are labelled as interpretation.

**1.4 Coordinates are checked.** Spot-check at least one known point after
plotting; datum and CRS mismatches move layers by hundreds of metres.

---

## §2 Label economy

Every symbol, colour and line type is identifiable from the map and its legend;
place names only where they serve the purpose sentence; long explanations go in
the caption. A legend entry exists for every visually distinct element on the map.

---

## §3 Projections and frames

**3.1 Choose the projection for the measurement.** Regional/local: UTM
(EPSG:326xx/327xx) or Lambert conformal; area comparisons: equal-area.
Antarctica: **EPSG:3031** (polar stereographic, true scale 71°S); Greenland:
**EPSG:3413** (true scale 70°N); mountain glaciers: local UTM. Global: Robinson,
Mollweide or Eckert IV — never plain lat-lon for area comparisons.

**3.2 Grid components are not east/north.** Velocity and strain grids in polar
stereographic frames have x/y components; rotate before reporting azimuths.

**3.3 Required frame elements.** Scale bar (or graticule labels at small scales),
north arrow when north is not up, frame coordinates, inset locator map for
regional maps.

**3.4 Sections.** Give azimuth, length, swath half-width for projected points and
vertical exaggeration (VE) on the figure.

---

## §4 Color

**4.1 Perceptually uniform maps** from `cmcrameri` (`batlow` sequential, `vik` /
`roma` diverging, `oleron` topography and bathymetry, `grayC` hillshade). Never
jet/rainbow.

**4.2 Semantic zero.** Diverging maps (elevation change, velocity change, residuals)
are centred on the physically meaningful zero, not the data midpoint.

**4.3 Log scales** for speed or strain-rate maps spanning orders of magnitude, stated
in the colour-bar label.

**4.4 Geological units** use the standard colour scheme of the map series you
follow (e.g. CGMW / ICS chronostratigraphic colours) and say so.

**4.5 CVD safety.** No red/green opposition; binary pairs remain distinct in
deuteranopia simulation.

---

## §5 Typography

At most three font sizes by role (labels, legend/annotation, ticks); ≥ 6–7 pt at
final print size; italic for water bodies and for interpretive labels where the
map series does so; units in every colour-bar label.

---

## §6 Map-family guidance

**6.1 Relief.** Hillshade under a semi-transparent colour layer; state illumination
azimuth if it matters for reading lineaments.

**6.2 Vectors.** Velocity arrows with a reference arrow and scale; GNSS ellipses at
stated confidence.

**6.3 Fields from gradients** (strain rates, stress) are masked where input data are
sparse or uncertain.

**6.4 Insets** connect visibly to the source region.

### PyGMT

```python
import pygmt
region = [-75, -65, -25, -15]
grid = pygmt.datasets.load_earth_relief(resolution="01m", region=region)
fig = pygmt.Figure()
fig.grdimage(grid=grid, projection="M12c", region=region, cmap="oleron", shading=True, frame=["af", "WSne"])
fig.coast(shorelines="0.5p,black", borders="1/0.3p,grey")
fig.plot(data="faults.gpkg", pen="0.8p,red")           # vector layer
fig.colorbar(frame=["a1000", "x+lElevation", "y+lm"])
fig.basemap(map_scale="jBL+w100k+o0.5c/0.5c+f")
with fig.inset(position="jTR+w3c+o0.2c", margin=0):
    fig.coast(region="g", projection="G-70/-20/3c", land="grey", water="white")
fig.savefig("map.pdf"); fig.savefig("map.png", dpi=300)
```

Polar stereographic in PyGMT: `projection="S0/-90/12c"` for Antarctica with
lon/lat limits, or plot already-projected EPSG:3031 grids on a Cartesian frame and
add a graticule separately. Test the frame on a known feature before adding data.

### cartopy / rioxarray

```python
import matplotlib.pyplot as plt, cartopy.crs as ccrs, rioxarray
from cmcrameri import cm
da = rioxarray.open_rasterio("velocity.tif").squeeze()      # EPSG:3031 raster
ax = plt.axes(projection=ccrs.SouthPolarStereo(true_scale_latitude=-71))
da.plot.imshow(ax=ax, transform=ccrs.SouthPolarStereo(true_scale_latitude=-71),
               cmap=cm.batlow, robust=True, cbar_kwargs={"label": "speed (m/yr)"})
ax.coastlines(resolution="10m", lw=0.4); ax.gridlines(draw_labels=True, lw=0.2)
```

R: `sf` + `terra` + `ggplot2` (`geom_sf`, `geom_raster`) with
`ggspatial::annotation_scale` and `annotation_north_arrow`.

---

## §7 Layout & narrative

One map, one message; location and context before detail (inset → regional →
detail panels); legends in whitespace, frameless; panel letters bold, top-left,
outside the frame.

---

## §8 Anti-patterns

- Area comparisons on an unprojected lat-lon map.
- Rainbow colour maps, or diverging maps centred on the data midpoint.
- A scale bar on a global or small-scale map where scale varies across the frame.
- Unsourced layers, or layers whose version is not stated.
- Azimuths read from polar-stereographic grid components as if they were geographic.

---

## §9 Render-then-verify

Open the exported image at final size and check: labels legible, scale bar correct
against a known distance, coordinates correct at a known point, colour map suitable
and CVD-safe, nothing hidden under legends or insets. Save the script and the
sources file with the figure.
