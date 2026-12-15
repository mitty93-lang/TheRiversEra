# BlockWitness v0.1.0

Given distinct objects and the permitted group sizes, count the possible ways to put every object into an unlabeled group. The result shows how many arrangements use exactly k groups, without assigning an order to the groups. This helps cross-check grouping models, teaching examples and finite combinatorics scripts.

    python -I -B blockwitness.py EXAMPLE.json

Python 3.10+, no dependencies. Supply JSON with items (0–128) and allowed_sizes (distinct integers from 1 to 128). The by_blocks array uses block count as its zero-based index; at zero items the empty partition counts once. For six labeled objects and sizes 2 or 3, there are ten arrangements of two triples and fifteen of three pairs, total 25. Repeated sizes produce exit 2 with no JSON.

The recurrence chooses all other members of the group containing a designated item, then counts the partition of the remaining set by group count. An unrestricted choice gives the standard [NIST DLMF Bell-number table and recurrence](https://dlmf.nist.gov/26.7). Exhaustive tests instead add one labeled item to an existing group or place it in a new singleton group. This counts labeled-object arrangements, not integer partitions of a total or groups with named roles.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
