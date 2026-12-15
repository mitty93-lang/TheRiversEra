# TreeCofactor v0.1.0

Compute the exact total weighted sum of spanning trees for an abstract undirected graph. Query how much of that sum comes from trees containing a selected edge. For classroom or mathematical software verification, the triangle fixture gives 2×3 + 2×5 + 3×5 = 31; 16/31 of the weighted sum contains the first edge.

    python -I -B treecofactor.py EXAMPLE.json

Python 3.10+, no dependencies. Specify 1–40 numbered vertices, an explicit zero-based root, edges as [u,v,positive integer weight], and up to 32 saved edge indices. The weight of a tree is the product of its edge weights. Disconnected inputs return zero total and null fractions. Self-loops or duplicated undirected edges fail with exit 2 and no JSON.

[Chaiken’s original matrix-tree theorem paper](https://doi.org/10.1137/0603033) generalizes the cofactor identity this program uses. The implementation applies fraction-free integer elimination. Per-edge weight is the total minus the weight sum with that edge removed. An independent enumerator tests connected edge subsets, compares every root and verifies Cayley complete-graph counts.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
