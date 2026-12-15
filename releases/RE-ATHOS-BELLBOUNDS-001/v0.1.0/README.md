# BellBounds v0.1.0

Find sharp teleportation fidelity bounds when the individual X- and Z-correction flip rates are known but their joint distribution is not. A fixed independent Bell-diagonal resource is allowed. This standalone mathematical companion to BellSignal is a qubit-channel simulation, not an experimental or operational claim.

    python -I -B bellbounds.py EXAMPLE.json

Input: exact flip_x and flip_z, and four Bell probabilities [I,X,Z,XZ], as quoted fractions or integers. Each reported extreme includes an attaining joint distribution, its both-flip probability and a Pauli-axis pure state witnessing that distribution’s worst fidelity. Average fidelity uses the uniform pure-state ensemble, not a single state. Invalid probabilities exit 2 without partial JSON.

Let x,z be the two marginals and q the probability of both flips. The unique table is (1−x−z+q, x−q, z−q, q). Its four nonnegativity requirements give max(0,x+z−1)≤q≤min(x,z), with every q in that interval attained. After convolution with the independent Bell resource, average pure-state fidelity is affine in q. The classical X and Z Bloch contractions depend only on their opposing bit marginal. Only the Y contraction varies with q; composing with a fixed Bell-diagonal resource multiplies each contraction by a constant, so only that one remains variable. The worst-state fidelity is the minimum of two constants and one affine function. Intersections can start an interior plateau, but neither can improve on both endpoints. Thus both sharp average and sharp worst-state extrema have endpoint witnesses in this specific model.

With ideal Bell resources and both flip marginals 1/4, average fidelity can be anywhere from 2/3 to 5/6; independence predicts 17/24. Worst pure-state fidelity can range from 1/2 to 3/4. Tests independently enumerate integer contingency tables and Pauli eigenaxis fidelity. [Bennett et al. (1993)](https://doi.org/10.1103/PhysRevLett.70.1895) establish the underlying qubit protocol; BellSignal implements the known-joint channel. Neither establishes the unknown correlation from marginal measurements alone.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
