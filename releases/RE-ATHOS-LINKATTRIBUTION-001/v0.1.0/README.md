# LinkAttribution

Recover the exact feasible Bell weights of an unknown simulated link from an effective swapped pair and a separately known combined link/readout distribution, under independent Pauli noise. This is the inverse of the SwapRelay calculation, not joint recovery of two unknown links. Use matching I/X/Z/Y label order and exact nonnegative probabilities.

The character transform on the two-bit XOR group diagonalizes the forward convolution. When a known coefficient is nonzero the unknown coefficient is fixed by division. A zero known coefficient erases information; the corresponding measured coefficient must be zero. The surviving linear equations include normalization. An extreme point of the resulting simplex section activates enough zero probabilities to complete a nonsingular system. Enumerating those zero sets therefore gives sharp component intervals and feasible attaining witnesses, including singleton cases. This numerical research runs offline and claims no physical calibration.

In the example, the identity and X probabilities can independently range from zero to 3/4, but sum to 3/4. The measured channel cannot distinguish them. Run `python -I -B linkattribution.py EXAMPLE.json`. An impossible lost coefficient exits 2. Tests generate complete independent forward convolution families on a quarter grid and replay witness vectors in the original basis.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
