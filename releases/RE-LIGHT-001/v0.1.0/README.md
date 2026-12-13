# LumenLattice v0.1.0

**The Rivers Era · Direct lighting and photometry · RE-LIGHT-001**

Compare lighting layouts before drawing up a room plan. Give LumenLattice the work-plane dimensions and each source’s position, downward lumens and beam spread. It calculates direct light across the plane, points out dim areas, and shows how a finer grid changes the answer. Use it to compare classroom layouts, workshop task lighting or exhibit prototypes; it is not a code-compliance assessment.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Run the example

```sh
python lumenlattice.py layout-example.json --refine
python lumenlattice.py layout-example.json --grid-csv four-distributed > workplane.csv
python -m unittest -q
```

The sample compares two centrally aligned fixtures with four distributed fixtures, both supplying 6,000 declared downward lumens. The 150 lx target is illustrative, not a recommendation. A finer grid compares equal-area cell-center samples, not continuous-plane extrema. Use the CSV to locate low points in a spreadsheet.

## How the model works

A horizontal plane receives direct illuminance proportional to intensity divided by distance squared, times a cosine for the incidence angle. Each fixture points vertically downward and uses an idealized intensity proportional to cosine raised to the chosen beam power. This intensity is normalized so integration over the lower hemisphere recovers the supplied downward flux. Beam power zero is uniform angular intensity; one is cosine intensity; larger values concentrate light near the axis.

Inputs assume no occlusion, wall reflections, daylight, manufacturing tolerance, color effects, or glare and use a point-source approximation. Do not treat nameplate total lumens as downward flux unless supported by fixture data. A grid estimate above total declared flux flags an under-resolved case; refine and inspect the geometry. For real specification, use measured photometry and applicable standards.

## Evidence

- [NIST candela realization](https://www.nist.gov/pml/sensor-science/optical-radiation/realization-candela), [NIST lux definition](https://www.nist.gov/glossary-term/26871), and [CIE photometric distance law](https://cie.co.at/eilvterm/17-25-104) support the units and point-source relation.
- The package independently checks inverse-square scaling, a closed-form off-axis point, and numerical integration over 20,000 annuli against the exact light entering the same disk.
- `EXAMPLE-RESULT.json` records the equal-flux design comparison, with mid-cell and refined-grid statistics. `EXAMPLE-GRID.csv` carries every sample for the distributed layout.

Python 3.10 or later. Original source MIT. Rebuild with `python package.py rebuilt.zip`.
