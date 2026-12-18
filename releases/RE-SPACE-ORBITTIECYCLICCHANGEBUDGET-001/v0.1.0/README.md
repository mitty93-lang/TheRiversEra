# OrbitTieCyclicChangeBudget v0.1.0

Follow-up to OrbitTieFiniteRepeatMix. A repeating campaign must account for the change from its last schedule back to its first. The model takes fixed two-world peak-bill vectors and minimizes the worse campaign-average bill over n assignments with a cap on cyclic schedule changes.

The search fixes the first schedule, then tracks the last schedule, changes to date and two cumulative bills. Prefixes with the same state have identical possible continuations, so one witness suffices. The closing change is charged at the end. For bill vectors (5,9),(8,6) and n=3, allowing zero or one cyclic change gives optimum 8; allowing two gives 7. One change is impossible on a closed campaign. Model prices are synthetic and the price world remains fixed throughout the campaign.

Run python -B cyclic_changes.py for 60 independent exhaustive literal input/horizon/cap checks. Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
