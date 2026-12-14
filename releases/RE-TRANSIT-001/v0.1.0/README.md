# TransitWindow v0.1.0

TransitWindow is an offline preflight for amateur observatories and student exoplanet programs. It checks a proposed observing block against the full predicted transit envelope, distinguishing blocks that contain the full estimate from blocks that would clip an ingress or egress. An explicit exclusion queue keeps rows with missing timing fields, incompatible time standards or reported timing variability out of the schedule.

```sh
python -B transitwindow.py nasa-ps-hot-jupiters.csv observing-blocks.csv
python -B -m unittest discover -v
```

Supply a saved NASA Planetary Systems CSV and a CSV with `block_id,start_bjd_tdb,end_bjd_tdb`. NASA midpoint and period are in days; its Planetary Systems transit duration is in hours. TransitWindow enumerates candidate cycles using the exact decimal endpoints of the period and epoch excursions, with asymmetric errors and correct reversal for negative cycle numbers. It then expands contact times by the upper duration excursion. The multiplier defaults to 1 and can be changed with `--uncertainty-multiplier`; it scales a rectangular parameter envelope, not a confidence interval. The program accepts only explicitly BJD-TDB ephemerides and blocks, never converts clocks, never checks telescope visibility and never controls equipment. Linear ephemerides do not account for unmodeled timing changes; referral to current measurements is part of an actual observing workflow.

The package includes four authentic rows from the [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/), [TAP](https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html), and [Planetary Systems field definitions](https://exoplanetarchive.ipac.caltech.edu/docs/API_PS_columns.html), which record original publication references. HAT-P-1 b is eligible, two other rows are excluded for unknown timing standards, and WASP-96 b is excluded for HJD-UTC. Example observing blocks are declared examples rather than telescope logs: one fully contains a model envelope, one clips it and one has no result. In the full example cycle 1659 is centered at BJD-TDB 2461387.864321840. The test suite independently compares expanded boundaries with all corners of a parameter box for 300 positive and negative cycles.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT code; NASA Exoplanet Archive and original scientific publications are credited for their ephemeris rows. This research has made use of the NASA Exoplanet Archive, which is operated by the California Institute of Technology, under contract with NASA under the Exoplanet Exploration Program.
