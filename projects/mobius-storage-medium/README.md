# Möbius Edge Storage Medium

A removable, expandable data-storage architecture developed by **Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC**.

## Overview

The Möbius Edge Storage Medium is a drive design built around a ribbon with a 180° half-twist. The ends of the ribbon are joined to form a continuous loop. This geometry joins the two original edges into one continuous boundary, creating a single reading path through both edge runs.

A fixed read head is positioned beside a flat section of the ribbon. During the first circuit, edge A passes the head. During the next circuit, edge B passes the same head. After two circuits, the original orientation returns. The medium continues circulating, so the controller can revisit any recorded address by following the same path.

![Möbius edge topology and address witnesses](drawings/T-02-topology-and-witness.svg)

The architecture combines the continuous transport of a loop with an explicit address for every recorded location. Its expandable design adds removable cartridges to grow storage capacity while preserving existing addresses.

## How the storage drive works

1. **Medium:** A removable, keyed cartridge holds the half-twisted ribbon. Recording stations are placed along its two original edge runs.
2. **Transport:** Guides carry the ribbon through a flat sensing window. The seam and twist are positioned away from the read window to maintain alignment.
3. **Address detection:** Independent edge-witness and station-position fields tell the controller which recorded location is passing the head.
4. **Block mapping:** The controller translates the requested logical address into a cartridge, edge run and station, then correlates it with the observed physical address.
5. **Data transfer:** The selected record is read and checked for integrity. The write design uses redundant record banks and generation metadata to recover from a partially completed update.

![Optical reader station](drawings/O-01-optical-station.svg)

![Drive data path](drawings/D-04-drive-data-path.svg)

The reference reader uses printed optical marks. A writable recording layer, matching transducer and persistence mechanism implement the write path specified in the [engineering design](MEDIUM-DESIGN.md).

## Addressing and capacity

Each run contains a defined number of station positions, represented by **L**. The first run occupies addresses 0 through L−1; the second run occupies addresses L through 2L−1. The controller distinguishes the two runs using their separate edge witnesses rather than relying on a lap counter.

The Rev A reference medium has 24 stations on each run:

| Physical location | Linear station addresses |
| --- | --- |
| Edge A, stations 0–23 | 0–23 |
| Edge B, stations 0–23 | 24–47 |

The 260 × 38 mm reference ribbon therefore contains 48 addressable sample sites using one fixed optical reader. Each printed station carries a position field, an edge witness, an eight-bit sample payload, registration and parity marks. Usable storage capacity depends on the recording density, record layout, redundancy and available physical media.

The continuous route can be traversed repeatedly. Capacity expands by incorporating additional recording stations or interchangeable cartridges.

## Expandable cartridge architecture (Rev B)

[Rev B](https://github.com/mitty93-lang/TheRiversEra/tree/545eb9d0c77ea4c8b8a2d8c7bc0c7bd670cf76ed/projects/mobius-storage-medium/expandable-rev-b) extends the single-ribbon drive to a cartridge library. Each cartridge has its own identifier and contributes another set of addressable stations without renumbering existing data.

The included Python host controller provides an offline implementation of cartridge insertion, address calculation, block reads, block writes and integrity checking using a SQLite-backed store.

Download [Rev B](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/545eb9d0c77ea4c8b8a2d8c7bc0c7bd670cf76ed/projects/mobius-storage-medium/expandable-rev-b/Mobius-Expandable-Storage-Rev-B.zip), extract it, then run the controller from the extracted directory (Python 3.9 or later):

```sh
python mobius.py lab.db init
python mobius.py lab.db add 0
python mobius.py lab.db add 1
python mobius.py lab.db locate 30
```

Addresses use hexadecimal notation. Address `30` (48 decimal) resolves to cartridge 1, edge A, station 0. The [Rev B README](https://github.com/mitty93-lang/TheRiversEra/blob/545eb9d0c77ea4c8b8a2d8c7bc0c7bd670cf76ed/projects/mobius-storage-medium/expandable-rev-b/README.md) includes the write and read examples.

## Engineering files

| Resource | Description |
| --- | --- |
| [Rev A complete design ZIP](Mobius-Edge-Storage-Medium-Design-Rev-A.zip) | Download the original design package |
| [Medium and drive design](MEDIUM-DESIGN.md) | Mechanical architecture, addressing, block layout, controller and recovery |
| [Dimensioned drawing set](drawings/MB-01-Rev-A-drawings.pdf) | Reference medium and optical station |
| [Printable medium](drawings/M-03-printable-coupon.svg) | Actual-size optical coupon artwork |
| [OpenSCAD source](cad/optical-station.scad) | Editable optical fixture |
| [STL model](cad/optical-station.stl) | Slicer-ready optical fixture |
| [Assembly instructions](assembly.md) | Print registration, seam construction and alignment |
| [Optical and data interface](interface.md) | Station coordinates, bit fields and decoding |
| [Bill of materials](bom.csv) | Parts, nominal dimensions and substitutions |
| [Rev B complete design ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/545eb9d0c77ea4c8b8a2d8c7bc0c7bd670cf76ed/projects/mobius-storage-medium/expandable-rev-b/Mobius-Expandable-Storage-Rev-B.zip) | Expandable architecture, host controller and supporting design files |

## Assemble the optical reference

1. Print the [coupon artwork](drawings/M-03-printable-coupon.svg) at 100% and check the 100 mm reference scale.
2. Fabricate the optical station using its [OpenSCAD](cad/optical-station.scad) or [STL](cad/optical-station.stl) file.
3. Construct and join the ribbon with a 180° half-twist, following the [assembly instructions](assembly.md).
4. Position the camera above the flat sensing window and align the two recorded edge runs with the [optical interface](interface.md).
5. Hand-index the reference medium through the guides and observe the recorded station, witness and payload fields.

The reference assembly uses a 100 × 64 × 4 mm base, 38.6 mm guide clearance and a 20 × 8 mm optical window. The [drawing set](drawings/MB-01-Rev-A-drawings.pdf) and bill of materials provide the remaining assembly dimensions. The printed medium is read-only; the separate recording-layer and write-head interfaces are defined in the engineering design.

## Contributing

Mechanical design, media materials, optics, electronics, controller firmware and host software are open contribution areas. Submit proposals through the repository's [contribution instructions](CONTRIBUTING.md), including the affected component, drawing revision, dimensions, interface changes and observed results.

## License and attribution

First-party design files are provided under the [NULLIFY Attribution License 1.0](LICENSE-SYNTHICSOFT-ATTRIBUTION), `LicenseRef-NULLIFY-Attribution-1.0`.

**Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.**
