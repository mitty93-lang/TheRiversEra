# ReportPuncture v0.1.0

Choose a fixed subset of binary report coordinates before any observations, to optimize a worst-case civilian optional-work reward under both a separate acquisition budget and hard reserve checkpoints. A profile supplies a true word; within the acquired coordinates, any indicated number of bits may be corrupted. Each selected coordinate charges its declared acquisition cost and a profile-dependent additive reserve burden. Burdens are provided against already aligned checkpoints; this is not a physical reserve, latency or communications simulation.

For any fixed subset, the sharp robust guarantee follows by taking the best feasible menu separately for each possible received word, then minimizing these values. Every menu must preserve all prefix checkpoints for all profiles compatible with the complete received word. Each feasible branch can independently attain its optimum because the menu choice occurs after the full word is known. Every permitted subset, including no observation, is finite and enumerated. Sorting by cost and retaining only strictly increasing guarantees gives the exact nondominated frontier. Ties retain one lexicographic subset witness and claim no unique general optimum.

In the synthetic instance the lowest acquisition-cost three-bit subsets use a high-burden bit and fail the first reserve checkpoint. One-error correction requires at least three distinct coordinates here because the two profile words differ at every coordinate. Choosing [1,2,3] in zero-based ordering costs five, charges three units, and attains eight guaranteed points. Under cost four the optimum is zero. Increasing the last coordinate burden by one removes the gain despite later reserve. This distinguishes redundancy from affordable redundancy.

Five extracted tests include an independent direct oracle over 160 pairs of codebooks/burdens/error-radius settings at seven budget levels (1,120 budgeted exact cases). The oracle independently enumerates masks, binary words, compatible profiles and feasible menus, applying every charge directly. For the error-distance principle, see R. W. Hamming, [Error Detecting and Error Correcting Codes](https://doi.org/10.1002/j.1538-7305.1950.tb00463.x), 1950. Eight coordinates at most; synthetic inputs only; no inferred empirical error rates, flight recommendation, or hardware claims.

Run `python -B -I reportpuncture.py EXAMPLE.json` and `python -B -m unittest -v` after extraction.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Original MIT release.
