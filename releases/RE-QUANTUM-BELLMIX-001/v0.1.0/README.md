# BellMix v0.1.0

An exact simulated qubit recovery result: maximize worst pure-state fidelity over a mixture of at most two full flag-conditioned Pauli policies. A recovery first samples one ordinary policy with a declared probability independent of the quantum input and the realized flag; it then uses that policy's Pauli choice for the observed flag. Allowed laws have one or two classical flags and a rational joint distribution with the residual Pauli. No physical channel is measured; no general CPTP optimum or transport claim is made.

For a Pauli channel with identity mass p_I, each of the three axis fidelities is p_I+p_P for P=X,Y,Z, and a pure-state fidelity is their convex combination with squared Bloch coordinates. Therefore its worst value is the minimum axis fidelity. On a pair of policies all three axes are affine in the mixing weight. Their lower envelope is piecewise affine, so a maximum is attained at a mixing endpoint or an intersection of two distinct axis lines. Enumerating all deterministic policies, all pairs and those rational intersections proves the output optimum over the stated family. Ties retain one valid witness. The proof does not imply mixtures of more than two policies, a general recovery channel, or a different performance measure cannot do better.

For the illustrative joint law, the best deterministic worst fidelity is 1/2. Mixing two policies with weight 5/6 on the second attains 13/24, while its mean becomes 49/90 versus 3/5 for the mean-optimal deterministic comparator. This separates average and robust objectives; the mean-optimal reference selects fidelity 9/20 in its worst input. Five tests include 64 independent joint fixtures and direct Pauli matrix applications on six exact eigenstates. An independent strict-inequality interval test rules out any better mix of any pair at the reported worst threshold, and checks the attaining witness.

Historical reference: Bennett et al., [Teleporting an Unknown Quantum State via Dual Classical and Einstein-Podolsky-Rosen Channels](https://doi.org/10.1103/PhysRevLett.70.1895), 1993. The declared residual noise and flag scenarios here are synthetic; no hardware, operations, network or empirical claim.

Run `python -B -I bellmix.py EXAMPLE.json` and `python -B -m unittest -v` after extraction. Standard library only.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Original MIT release.
