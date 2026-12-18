# OrbitTieDiagnosticPhaseFrontier v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

After cutting diagnostic 4 recall from two ticks to one, the best of all six forward-shortening positions changes from phase 4 (66 retained orders) to phase 3 (70). That is not a superset improvement: the two optimum sets share 64 orders, two work only under the old optimum, and six only under the new optimum. Reducing recall from one tick to zero leaves the exact retained-order sets unchanged at every forward position, not merely the counts.

This follows the targeted phase-pivot study by comparing every phase and exact set membership. Fixed expiry six, original 76 reference orders, four robust reports with one wrong and one visibly missing report allowed. A phase is shortened by one where its gap exceeds one. Independent literal age/report oracle checks all 1,368 service/phase/order combinations. Run python -m unittest -v. Synthetic fixture only.
