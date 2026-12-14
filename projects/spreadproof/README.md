# SpreadProof v0.1.0

Audit decimal measurements for numerical stability. SpreadProof calculates sample mean, sample standard deviation, and lag-one autocorrelation using rational intermediate arithmetic, then reports an intentionally naive floating-point variance formula separately as a diagnostic. Suitable for experimental-data reviewers and numerical methods teaching.

Run `python -B spreadproof.py Michelso.dat` with Python 3.10+. Supply a one-column decimal text file or the NIST StRD reference layout. The report keeps input SHA-256 and 40-digit decimal output. The deliberately naive result is not the reference and can show cancellation; undefined autocorrelation is null.

Benchmark: 100 observed historic speed-of-light-in-air values reproduce NIST's 299.852400 mean and 0.0790105478190518 sample standard deviation at published precision. A separate NIST-generated stress control has 1,001 rows and exact standard deviation 0.1; it exposes the bad naive calculation. [Observed data](https://www.itl.nist.gov/div898/strd/univ/data/Michelso.dat) · [Certified observed summary](https://www.itl.nist.gov/div898/strd/univ/certvalues/michelso.html) · [Stress data](https://www.itl.nist.gov/div898/strd/univ/data/NumAcc4.dat) · [Certified stress summary](https://www.itl.nist.gov/div898/strd/univ/certvalues/numacc4.html). Original source bytes are preserved, including CRLF. Run `python -B -m unittest -v` for controls.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Credit: NIST Statistical Reference Datasets. See LICENSE and NOTICE.
