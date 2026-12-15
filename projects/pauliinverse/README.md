# PauliInverse v0.1.0

Recover sharp probability bounds for an effective Pauli channel from exact or interval-valued measurements of axis state fidelity. BellSignal maps errors to channel fidelity; this mathematical companion solves the inverse constraint problem. It uses only exact rational synthetic inputs and makes no physical measurement or control claim.

    python -I -B pauliinverse.py EXAMPLE.json

Supply a JSON dictionary of X, Y and Z fidelity ranges, written as [lower,upper] with quoted fractions or integer endpoints. Omit an axis if unobserved. A single exact point uses equal endpoints. For each I/X/Y/Z error probability the result gives the minimum and maximum and an attaining probability/axis witness. Bounds can be attained at different channels. Incompatible constraints return feasible false; inverted bounds exit 2 with no partial output.

For a Pauli channel, an axis eigenstate survives with fidelity p_I+p_axis. The inverse affine map is p_I=(x+y+z−1)/2, p_X=(1+x−y−z)/2, p_Y=(1−x+y−z)/2, p_Z=(1−x−y+z)/2. Nonnegativity is the image of the probability simplex. Intersect it with the observations as exact half-spaces, enumerate all independent triples of bounding planes, and retain feasible vertices. This polytope is bounded, including the no-observation case; if it is nonempty each linear probability extreme occurs at a vertex (also for degenerate intersections). Tests independently enumerate rational probability grids for quarter-aligned boxes, and verify each witness.

Effective channel recovery does not distinguish classical flips from Bell-resource errors: for any observed probability vector P, an ideal classical channel with Bell vector P, and an ideal Bell resource with classical vector P, have the same effective channel. Separate source constraints are required. [Bennett et al.](https://doi.org/10.1103/PhysRevLett.70.1895) provide the protocol; the inverse model and checks are derived here.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
