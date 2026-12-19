---
name: seismotectonics
description: >
  Retrieve, clean and interpret earthquake catalogues and focal mechanisms
  for tectonic analysis with ObsPy (Beyreuther et al. 2010, github.com/obspy/obspy)
  FDSN clients (USGS, ISC, EarthScope/IRIS, EMSC), Global CMT moment
  tensors and Slab2 geometry. Reach for this skill to compute magnitude of
  completeness and Gutenberg-Richter b-values, make depth sections across
  subduction zones and rifts, plot and classify focal mechanisms, invert
  them for stress, sum moment tensors (Kostrov) and compare seismic with
  geodetic deformation.
license: Apache-2.0
category: geomodels
metadata:
  display-name: Seismotectonics (ObsPy)
  adapted-from: chai1 (Claude Science bundled skill, Apache-2.0) - section layout and tone; domain content replaced
  verification: ObsPy 1.5.2 FDSN client keys USGS, ISC, IRIS, EARTHSCOPE, EMSC and obspy.imaging.beachball.beach checked in a test environment on 2026-12-19. Global CMT and Slab2 access routes must be taken from their own pages at run time.
  third_party:
    - kind: service
      name: FDSN event web services (USGS, ISC, EMSC, EarthScope)
      info_url: https://www.fdsn.org/webservices/
---

# Seismotectonics (ObsPy)

ObsPy's FDSN client turns any compliant data centre into a catalogue query, so
a regional seismicity dataset is one call. The work is in what comes after:
mixed magnitude types, changing network completeness, fixed depths and aftershock
clustering all bias b-values, rates and depth sections unless handled explicitly.

## Running it

```python
from obspy import UTCDateTime
from obspy.clients.fdsn import Client
cl = Client("USGS")                    # or "ISC", "EMSC", "EARTHSCOPE"
cat = cl.get_events(starttime=UTCDateTime("1990-01-01"), endtime=UTCDateTime("2026-01-01"),
                    minlatitude=-25, maxlatitude=-15, minlongitude=-75, maxlongitude=-65,
                    minmagnitude=4.0)
rows = [(e.origins[0].time.datetime, e.origins[0].latitude, e.origins[0].longitude,
         (e.origins[0].depth or float("nan"))/1000, e.magnitudes[0].mag, e.magnitudes[0].magnitude_type)
        for e in cat]
```

Record provider, query parameters, query date and number of events; split large
queries by time window. The ISC Bulletin (reviewed) lags real time by about two
years; ISC-GEM is the homogenized reference for large historical events.

Statistics: completeness Mc by maximum curvature + 0.2 or goodness-of-fit
(Wiemer & Wyss 2000), per period when the network changed; b-value by Aki (1965)
maximum likelihood, b = log10(e) / (M̄ − (Mc − ΔM/2)), with the Shi & Bolt (1982)
uncertainty; declustering (Gardner–Knopoff, Reasenberg, or nearest-neighbour
Zaliapin) whenever rates or b are compared between periods, with parameters stated.

Focal mechanisms: Global CMT for Mw ≳ 5 since 1976, regional catalogues below;
plot with `obspy.imaging.beachball.beach` or PyGMT `meca`; classify by Frohlich
(1992) or Zoback (1992) regimes; invert for stress with STRESSINVERSE (Vavryčuk
2014) or SATSI (Hardebeck & Michael 2006), which handle the nodal-plane ambiguity;
Kostrov-sum moment tensors for a seismic strain-rate tensor and compare with
`gnss-strain` results. Slab2 (Hayes et al. 2018) grids give slab depth, dip and
thickness for trench-normal sections and for classifying events as interface,
intraslab or upper plate.

## Mixed magnitude types make b-values meaningless

Catalogues combine mb, Ms, ML and Mw. A b-value over a mixture reflects the
magnitude scales as much as the physics. Use one type, or convert with a stated
regression, and report n above Mc and the bin width.

## Fixed depths look like a fault

Many shallow events are assigned fixed depths (often 10 or 33 km). In a depth
section they form a horizontal line that can be mistaken for a detachment. Flag
fixed-depth events (depth type or exact repeated values) and plot them separately.

## Errors worth recognizing

| You see | It means / do this |
|---|---|
| `FDSNNoDataException` | No events match: widen the window or lower `minmagnitude`; it is not a network error. |
| Request times out or is refused for long periods | Too many events per request: split by year. |
| b-value ≫ 1.5 or ≪ 0.6 | Mc too low (incomplete data), swarm or aftershock contamination, or mixed magnitudes; recheck before interpreting. |

---

**Next:** map events and mechanisms with `geo-maps`, and compare the seismic
strain rate with `gnss-strain`.
