# CatchUniform v0.1.0

Check whether recorded catch cans received water evenly. Compare the lower-quarter average with the overall average, and get the Christiansen overall variation index. Run it on saved collections from multiple zones so low-quarter coverage and general variation stay distinct.

Run `python3 -I -B catchuniform.py EXAMPLE.json`. Supply JSON with named `zones`, each containing equal-footprint, equally representative readings in the same unit. This version requires 4–4,000 values per zone in multiples of four so it never rounds cohort size. The shortest acceptable input is a software boundary, not field sampling guidance. Missing/non-numeric, all-zero or incomplete collections exit 2 with no JSON. Explicit measured zeros matter and are retained. No valve control or watering recommendations are included.

Known example: [Ristvey et al., Lower Quarter Distribution Uniformity (UC ANR reprint, p. 20)](https://ucanr.edu/sites/UCNFA/files/362026.pdf#page=5). The published twelve-volume example has overall mean 24.5 mL and lower-quarter mean 16 mL, reported as roughly 65%; this tool returns the exact 3200/49 percent. The index also uses summed absolute deviations from the mean; 200 independent checks use twice the positive deviations instead.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT; published numerical example attributed above.
