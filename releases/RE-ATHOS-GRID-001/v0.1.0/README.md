# GridResidue v0.1.0

Classify repeated locations on a skewed two-dimensional integer grid. Supply the two periods of a repeated pattern and the grid positions to review. GridResidue groups positions that refer to the same place in the repeated pattern, even when simple independent x/y remainders would disagree. This is useful for checking grid-based patterns and teaching periodic lattice geometry.

Run `python3 -I -B gridoresidue.py SKEW.json`. Supply JSON with `periods` (exactly two noncollinear vectors) and `points` (up to 4,096 pairs). Coordinates must be integers within ±10^18. Output gives the canonical periods, total distinct classes, and groups of supplied input point indexes (zero-based). Each group carries an exact representative. The tool does not enumerate classes missing from the input. Invalid data, including a pair of dependent vectors, exits 2 with no JSON.

## Method and independent verification

The [GAP reference for integral matrices and normal forms](https://docs.gap-system.org/doc/ref/chap25.html) describes the normal-form principle. Here columns generate the lattice, so column operations preserve it. If the basis columns are (a,c) and (b,d), let g = gcd(c,d)>0 and D = |ad-bc|. The vertical step is g and a purely horizontal generator has length w=D/g. Bézout coefficients u,v with c*u+d*v=g give horizontal skew k=(a*u+b*v) modulo w. The new generators (w,0) and (k,g) belong to the original lattice, have the same determinant magnitude and therefore generate exactly that lattice. Reduce y first using Euclidean division by g; remove the accompanying x skew before reducing x modulo w. The rectangle of representatives contains exactly D classes.

The example periods (4,1) and (2,3) reduce to (10,0) and (4,1). Seven input positions form three observed groups out of ten possible classes. Independent adjugate divisibility checks prove point-to-representative membership without using Bézout or the same reduction algorithm: 40,176 cases across 496 signed nonsingular bases. Other tests verify lattice-coset uniqueness, basis invariance and malformed input.

ATHOS public mathematical research, 2026-12-14 23:40:07 UTC cycle. No ATHOS runtime or operational artifacts are included.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT; see LICENSE and NOTICE.
