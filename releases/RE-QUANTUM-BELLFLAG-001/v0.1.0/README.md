# BellFlag v0.1.0

Exact qubit-state teleportation simulation with a declared joint distribution over residual Pauli errors and a classical flag received before recovery. Ideal teleportation is the mathematical reference; the joint law describes an abstract post-teleportation Pauli channel and side information. The flag is assumed reliable and its joint law known. It is not a measurement of the input state, a hardware result, a networking claim, or transport of matter.

The recovery chooses one Pauli per received flag. For a Pauli channel, entanglement fidelity to the identity is the probability of residual identity because the other three Paulis map a maximally entangled input to orthogonal Bell states. A chosen correction cancels precisely the matching residual Pauli, up to global phase. Thus the identity probability for a policy is the sum, over flags, of the joint mass for the selected Pauli. Maximizing each flag row separately gives the exact optimal entanglement fidelity within this recovery family. A decoder ignoring the flag instead maximizes the marginal mass. The latter cannot do better because any constant decoder is allowed in the flag-aware family.

For a pure state with Bloch vector (x,y,z), fidelity is residual I mass plus X,Y,Z masses weighted by x squared, y squared and z squared respectively. Uniform averaging gives (1+2p_I)/3; minimizing for this selected decoder gives p_I plus the least other mass. That reported worst-case fidelity is not claimed optimal over all recovery policies. Zero-mass flag rows may choose any correction without affecting results.

For the synthetic joint law each of two flags gives its associated I/X error mass 3/8 and the other error mass 1/8. Ignoring the flag gives mean pure-state fidelity 2/3; using it gives 5/6 and raises selected-policy worst fidelity 1/2 to 3/4. The independent oracle applies every candidate matrix product directly to all six Pauli eigenstates using integer Gaussian components (up to their exact normalization). It exhausts both recovery classes for 36 exact two-flag joint laws and checks the minima and averages; five tests include CLI golden output and a no-gain independent flag control.

Historical reference: Bennett et al., [Teleporting an Unknown Quantum State via Dual Classical and Einstein-Podolsky-Rosen Channels](https://doi.org/10.1103/PhysRevLett.70.1895), Physical Review Letters 70 (1993). The exact flag-conditioned comparison here is a finite synthetic derivation.

Run `python -B -I bellflag.py EXAMPLE.json` and `python -B -m unittest -v` after extracting. Standard library only.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Original MIT release.
