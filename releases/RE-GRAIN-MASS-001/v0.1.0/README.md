# GrainMassBalance v0.1.0

Check recorded changes in grain weight against the amount explained by water removal alone. The tool reports initial dry mass, predicted final mass, and a signed dry-mass discrepancy when an observed final weighing is supplied. A discrepancy is something to investigate rather than a claim that any specific loss occurred.

Run `python3 -I -B grainmassbalance.py EXAMPLE.json`. The JSON array holds batches with initial mass, initial wet-basis moisture percentage, final wet-basis moisture percentage, and optional observed final mass. Use a consistent mass unit within a row. Invalid inputs exit 2 without JSON. This offline mass balance is not a drying recipe, crop safety check, or pricing recommendation.

[Purdue Extension NCH-61](https://www.extension.purdue.edu/extmedia/nch/nch-61.html) provides the 1,000-pound example from 25% to 15.5% moisture. Conserving 750 lb of dry solids implies 150000/169 lb final mass and 19000/169 lb water removed (about 112.43 lb). The independent test starts from separately chosen dry and water masses, converts them to wet-basis percentages, and verifies recovery on 924 combinations.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT; Purdue example separately credited.
