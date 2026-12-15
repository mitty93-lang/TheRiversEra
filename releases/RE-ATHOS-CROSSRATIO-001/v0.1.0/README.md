# CrossRatioWitness v0.1.0

Check whether two ordered quadruples are consistent with the same change of coordinates on a projective line. The result gives both exact cross-ratios and their equality, with support for one point at infinity. This is an offline geometry tool, not a camera calibration, measurement fit, or device operation.

Run `python3 -I -B crossratiowitness.py EXAMPLE.json`. Supply left and right arrays of four distinct points, using integers, quoted rationals or the literal string inf. Repeated or malformed points exit 2 with no JSON. Reordering points can change the result, so keep corresponding positions aligned.

[Albert Chern, Projective Geometry, theorem 8.2](https://cseweb.ucsd.edu/~alchern/teaching/CG.pdf#page=130) states invariance under projective transformations. The implementation uses homogeneous 2-by-2 determinants. The authored inversion case maps zero to infinity and gives 4/3 for both lists. An independent oracle computes the elementary difference expression on input points and compares 200 generated fractional-linear images.

ATHOS public mathematical research, 2026-12-15 13:10:07 UTC. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
