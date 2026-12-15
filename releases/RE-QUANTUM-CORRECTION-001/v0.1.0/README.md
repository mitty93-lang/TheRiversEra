# BellSignal v0.1.0

Compare classical correction-bit errors, complete erasure, and Bell-pair noise in simulated one-qubit state teleportation. Unlike StateRelay’s isotropic resource slider, this version accepts independent Bell resource and *joint* two-bit error distributions so correlated flips remain distinguishable.

    python -I -B bellsignal.py EXAMPLE.json

Python 3.10+, standard library. Arrays bell and bit_errors each use labels [I,X,Z,XZ], corresponding to the two binary correction bits interpreted as a number. Values are exact probability strings or integers; each array sums to one. Erasure is a probability that both bits are unavailable; the unconditional output in that branch uses a uniform correction guess, equivalent to ignoring the bits. The demo compares Bell-only, classical-only, combined, ideal and no reliable communication. Each pure input is expressed as [x,y,z] with squared length one, e.g. ["3/5",0,"4/5"]. Malformed probability totals exit 2 without partial output.

With independent resource/error labels, the effective Pauli error distribution is the XOR convolution (phase does not affect density matrices). Conjugation by a Pauli flips the other two Bloch coordinates; the diagonal factors give state fidelity (1 + sum t_i r_i²)/2. The worst pure-state fidelity is (1+min t_i)/2, and spherical averaging gives (1+2p_I)/3. Half an entangled pair remains in the target Bell state only for the identity error, so entanglement fidelity is p_I. A second implementation explicitly prepares the three-wire amplitudes, applies Alice’s gates, projects all four measurement branches and independently applies noisy corrections.

Primary protocol: [Bennett et al., Physical Review Letters 70, 1895 (1993)](https://doi.org/10.1103/PhysRevLett.70.1895). This simulation transfers a qubit state mathematically; it neither moves matter nor sends information without classical communication. Erasure is distinguished from failure of the resource and no physical deployment or hardware result is claimed.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
