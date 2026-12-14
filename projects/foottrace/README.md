# FootTrace v0.1.0

FootTrace helps records stewards and surveying students review old measurement tables without quietly swapping the U.S. survey foot for the international foot. It reads saved CSV records and reports each result in SI units, the original basis, the calculation as an exact fraction, and the numerical effect of using the other basis.

Run with Python 3.10+: `python -B foottrace.py benchmark.csv`. Use columns `id,value,unit,basis`; units are ft, sq-ft, acre and acre-ft. Specify international or us-survey explicitly. Modern conversion uses exactly 0.3048 m per foot; the legacy basis uses exactly 1200/3937 m. The tool does not infer a coordinate reference system, change legal records, or recompute a parcel boundary.

The six reference records reproduce [NIST’s published comparison](https://www.nist.gov/pml/us-surveyfoot/revised-unit-conversion-factors) at its printed precision, including 4046.8564224 vs 4046.872609874 m² for one acre. Original NIST comparison page SHA-256: `89cd303a9dd93d975516c861e3523335b1ac694374f01065c8a596c488538ac7`. See the [NIST SI conversion guide](https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors) for the definitions. Run `python -B -m unittest -v` to verify the benchmark and input checks.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
