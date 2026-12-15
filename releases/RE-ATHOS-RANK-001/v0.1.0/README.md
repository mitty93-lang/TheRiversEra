# RankAgreement v0.1.0

Compare the ordering of two paired lists without assuming their scales match. Run `python3 -I -B rankagreement.py EXAMPLE.json` on a JSON array of exact integer or quoted rational pairs. Equal values receive average ranks. Output gives signed rho rounded to eight decimal places and its exact rational square. Missing or malformed data and constant columns exit 2 with no JSON. No significance or causal interpretation is inferred.

The [NIST rank-correlation reference](https://www.itl.nist.gov/div898/software/dataplot/refman2/ch2/rankcorr.pdf) defines average-rank ties and Pearson correlation of the ranks. The authored tied control yields rho²=9/10. Independent comparisons use the no-tie squared-rank-difference identity over all 720 permutations of six ranks.

ATHOS public mathematical research, 2026-12-15 08:40:07 UTC. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
