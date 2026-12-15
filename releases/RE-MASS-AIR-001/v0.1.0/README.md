# AirMassCorrection v0.1.0

Reconcile saved balance readings when the sample and reference weights displace different amounts of air. The tool reports the mass implied by the equal-force model and the amount to add to the indicated reading. It keeps the calculation exact so you can audit sign and rounding separately.

Run `python3 -I -B airmasscorrection.py EXAMPLE.json`. Supply a list of [indicated mass, air density, sample density, reference density] rows. Use kg/m³ for all three densities; outputs retain the indicated mass unit. All numbers are integers or quoted exact decimals/fractions. Invalid values exit 2 without JSON. This is a worksheet companion for archived data, not a calibration certificate or a correction for an unspecified balance.

[NIST SOP 2, Applying Air Buoyancy Corrections](https://www.nist.gov/system/files/documents/2019/05/13/sop-2-applying-air-buoyancy-20190506.pdf) discusses the reference-air and density conventions. NIST's normal air density 0.0012 g/cm³ and 8.0 g/cm³ reference weight density become 1.2 and 8,000 kg/m³. At equal sample and reference density the correction vanishes; the authored 1,000-unit lower-density case gives about +1.051262 units. Independent checks reconstruct displaced-air mass on both balance sides for 144 cases.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
