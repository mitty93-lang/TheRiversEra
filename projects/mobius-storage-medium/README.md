# Möbius Edge Storage Medium · Design Release Rev A

**Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC**

This release specifies a removable storage medium that puts two edge runs on a single continuous route. A half-twist at the seam makes the next lap present the other edge run to the same fixed head. Each run has its own witness so the controller can distinguish addresses with the same longitudinal position.

[Complete design ZIP](Mobius-Edge-Storage-Medium-Design-Rev-A.zip) · [End-to-end design](MEDIUM-DESIGN.md) · [Drawing set](drawings/MB-01-Rev-A-drawings.pdf) · [Contribute](CONTRIBUTING.md) · [License](LICENSE-SYNTHICSOFT-ATTRIBUTION)

## What’s included

- **Medium:** dimensional 260 × 38 mm printable read-only coupon, 24 stations per edge run, two edge witnesses, seam guards and optical code layout.
- **Reader:** fixed edge window, dimensioned plan and section, OpenSCAD base and STL, guides, optical mask and material list.
- **Controller:** physical-to-logical address map, read and write state machines, generation anchors, bank and selector rules, status interface, and bounded recovery behavior.
- **Build instructions:** duplex registration, seam assembly, focus and alignment, experiment contributions, and a clear separation between the printed reader reference and the proposed writable medium.

## Build the reference assembly

1. Read [MEDIUM-DESIGN.md](MEDIUM-DESIGN.md), then print the [coupon artwork](drawings/M-03-printable-coupon.svg) at actual size. Use its 100 mm scale bar.
2. Follow [assembly.md](assembly.md). The fixture is available as [editable OpenSCAD](cad/optical-station.scad) and a [ready-to-slice STL](cad/optical-station.stl). The [bill of materials](bom.csv) specifies nominal parts and substitutions.
3. Connect the data path in [D-04](drawings/D-04-drive-data-path.svg) using the [optical interface](interface.md). Read-only printed cells prove out the address interface; the write-capable stage uses the separate media, write head and persistence interfaces in the full design.
4. Use [CONTRIBUTING.md](CONTRIBUTING.md) to submit mechanical, electronics, controller or media changes. Include exact drawing revision and observed results.

The downloadable ZIP contains the same editable design sources. No hardware is shipped with the release. The printed optical reference and a future writable drive share the address and recovery design; they are different build stages.

First-party design files use [NULLIFY Attribution License 1.0](LICENSE-SYNTHICSOFT-ATTRIBUTION), `LicenseRef-NULLIFY-Attribution-1.0`. Required credit: **Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC**.
