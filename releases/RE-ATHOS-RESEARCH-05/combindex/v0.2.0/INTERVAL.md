# CombIndex interval-constrained subset ranking
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

For fixed subset size k and disjoint color categories, each category can
now have an inclusive lower and upper count instead of an exact quota.
Compute the count of feasible subsets and either rank an increasing
subset lexicographically or unrank a zero-based index. These are
abstract educational combinatorics.

After a prefix, for each category with suffix availability a and
remaining allowed range [lo,hi], form the polynomial
sum C(a,v) x^v, over lo <= v <= hi. The coefficient at the remaining
subset size in their product gives the prefix completion count.
Bounded exact-integer convolution computes this without listing all
subsets. Successively skip or choose prefixes using those counts.
Invalid bounds, infeasible inputs and excessive work fail explicitly.

    python -B interval_index.py interval-example.json
    python -B -m unittest -v

Sample: 21 feasible subsets, rank 5 is [0,3,5], realized counts [1,0,2].
Direct enumeration checked 8,176 feasible rank/unrank cases and 3,346
infeasible cases across every two-color layout of size 1..6. A
128-symbol, four-category midrank also round-trips. All ten native tests
passed, including the original and exact-quota tests. Finite educational arithmetic.
