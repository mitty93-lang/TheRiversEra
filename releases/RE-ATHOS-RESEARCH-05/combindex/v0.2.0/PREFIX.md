# Exact color-quota lexicographic prefix interval
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

A finite list of colored positions, a fixed sample size k, and lower
and upper quotas for each color define an ordered family of subsets.
A caller who wishes to divide work by a chosen starting prefix can use
this worksheet to find the exact contiguous rank interval without
enumerating the full family.

    python -B prefix_index.py prefix-example.json

The example has sixteen feasible three-position subsets; those starting
with positions 0 and 2 occupy the zero-based interval [4,5), containing
one subset. An empty prefix covers the full family, and infeasible
prefixes return the zero-width insertion interval. Positions are strictly
increasing and zero-based. The interval is half-open.

At each prefix position, sum the suffix completion counts for every
smaller alternative. The completion count is the coefficient of the
remaining subset-size variable in the product of truncated binomial
polynomials, with lower/upper quota residuals after selected positions.
This is exact integer arithmetic and avoids enumerating subsets; a
bounded coefficient workload protects the local worksheet. The number
of completions is the interval width; all extensions are contiguous in
lexicographic order.

Independently enumerate all feasible combinations for every checked
small color string, quota selection, k, and prefix. 188,410 prefix cases
matched exactly (151,614 empty); the 128-position four-color case
matched both endpoint ranks using the separate interval ranker. All
13 tests ran through the actual source and command-line package.
This is an educational finite combinatorial enumerator.

    python -B -m unittest -v test_prefix_index test_interval_index test_quota_index test_combindex
