# CombIndex disjoint color quotas
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

Rank and unrank subsets in lexicographic order under prescribed counts
for each disjoint color category. The worksheet accepts up to 512
ordered symbols labelled by color indices, up to 32 quotas, and either a
zero-based rank or the exact increasing subset. This is educational
combinatorics.

For any fixed prefix, the number of feasible suffixes equals the
product of binomial coefficients C(remaining availability, remaining
quota) over the categories. For rank, add the completion counts of each
earlier candidate at the next position. For unrank, descend through
those counts while subtracting exhausted prefix blocks. No enumeration
of the full space is required.

    python -B quota_index.py quota-example.json
    python -B -m unittest -v

The sample has 12 feasible subsets; zero-based rank five is [1,2,5].
Independent direct enumeration compared 21,845 filtered subsets for
every binary color layout up to seven symbols. A 512-symbol,
four-category midrank roundtrip and invalid input cases also passed.
Prior unrestricted rank/unrank tests remain included. Initial parent
directory name mismatch corrected by using the verified clean source
and exact original public v0.1.0 archive linked in README.
