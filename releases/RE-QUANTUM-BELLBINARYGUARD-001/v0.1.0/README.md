# BellBinaryGuard v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC · MIT

For two modeled Pauli links with identical two-element error support {I,P}, unknown coupling and known separate marginals, find the robust correction in {I,P}, with an option to draw the correction privately after the joint input law is selected. BellCouplingBounds identifies a cancellation interval; this follow-on asks what intervention maximizes worst-law average fidelity.

Write a and b for the identity marginals. Their joint identity entry ranges from max(0,a+b−1) to min(a,b), and cancellation probability z ranges from |a+b−1| to 1−|a−b|. Let r denote probability of choosing I. Corrected identity probability is (1−r)+(2r−1)z; the worst law is at an endpoint. The lower envelope as a function of r is affine on either side of 1/2, so its maximum occurs among 0,1/2,1. If the cancellation interval lies on one side of 1/2, the favorable deterministic correction is optimal. If it strictly straddles 1/2, a fair hidden draw is strictly better than both deterministic corrections. A boundary touching 1/2 permits ties. Average pure-state fidelity for a Pauli mixture is (1+2w)/3, where w is corrected identity probability.

With both marginals 1/2, no fixed correction guarantees nonzero identity probability. A fair hidden draw guarantees 1/2, increasing guaranteed mean fidelity from 1/3 to 2/3. The draw is independent of the errors and unavailable to any law-selection mechanism; the result does not cover revealed draws, general Pauli mixtures, or hardware. Independent integer transport tables and direct coin grid agree for 649 marginal families; the grid includes all three candidate optima and is a check, not the analytical proof. CLI test included.

Background: Bennett et al., Phys. Rev. Lett. 70, 1895 (1993), DOI 10.1103/PhysRevLett.70.1895. The result is a synthetic recovery game, not hardware validation.
