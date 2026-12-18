# OrbitTieDiagnosticPhaseSpeedPivot v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

The preceding controlled benchmark found that recall speed, rather than timing information, could reverse the ranking of forward phases 3 and 4. This release tests whether a single partial recall acceleration suffices. It compares each of four original two-tick diagnostic recalls at service one or zero, leaving the other recalls unchanged.

Originally phase 4 leads 66 to 60. Cutting only diagnostic 4 from two ticks to one instead makes phase 3 lead 70 to 66. Cutting that diagnostic to zero does not increase either count in this comparison. None of the other three single-path accelerations reverses the ranking. Diagnostics name measurement identities; phases name forward positions.

Independent literal oracle checks all 1,368 original/changed-service, order and phase cases. Fixed four robust flags, expiry six, same 76 original reference orders. Run python -m unittest -v. Synthetic evidence, not an operational system claim.
