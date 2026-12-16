# BellFrameBudget v0.1.0

Exact modeled mean fidelity for two independent synthetic Pauli channels, with up to three sender flags, two receiver flags and a bounded one-way classical symbol. Both parties select Pauli frame corrections. The sender sees only its own flag and sends a symbol; the receiver sees that symbol and its own flag. No hardware or network-performance claim.

For each symbol absorb its first receiver correction into the sender correction. Its second receiver correction is then one of four Pauli differences up to phase. Conversely every such table is realizable. Enumerate up to K allowed differences and optimize the sender correction and symbol for each flag independently. Sum the row maxima to attain the exact identity probability, then transform by (1+2p)/3. A randomized choice cannot improve this linear mean objective over the best deterministic policy. One symbol recovers the separated case, two implement one bit, and three can convey the complete sender flag in the modeled family.

For the frozen example the identity totals are 315/1120, 318/1120 and 319/1120; the mean fidelities are 175/336, 439/840 and 293/560. The independent oracle enumerates whole correction tables and derives their differences and scores from direct matrices on six axis eigenstates: 18 other cases plus the strict golden gap. Run `python -B -I bellframebudget.py EXAMPLE.json` and `python -B -m unittest -v` after extraction.

Historical reference: Bennett et al., [Teleporting an Unknown Quantum State via Dual Classical and Einstein-Podolsky-Rosen Channels](https://doi.org/10.1103/PhysRevLett.70.1895), 1993. All fixtures are synthetic. Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Original MIT.
