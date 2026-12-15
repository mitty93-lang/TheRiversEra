# TetherBudget v0.1.0

Invert a fixed ideal static tether profile: find the largest candidate strength safety factor that fits a terminal-tension limit and total tether-material budget. TetherSegments sweeps user-selected factors; this mathematical companion certifies the boundary on a fixed 0.001 grid.

    python -I -B tetherbudget.py EXAMPLE.json

Inputs use N, kg, metres, density in kg/m³, ultimate stress in Pa, and nonnegative acceleration in m/s². Each row is [length,density,ultimate_stress,acceleration,entry_point_force]. Search factors 1–5. The exponent at factor five must not exceed twelve. The output separates proven fit from possible fit and returns outward-rounded bounds on both budgets in micro-units at the reported grid certificates. Invalid material values exit 2. Signed acceleration, aircraft, dynamics and deployment are outside this civil study.

For safety factor f and material ratio k=ρ/ultimate stress, each cell transfers tension by exp(f k g ℓ), after its point force. Mass increases by T_in(exp(f k g ℓ)−1)/g for g>0, or T_in f k ℓ for g=0. Both coefficients and every incoming tension are nonnegative and nondecreasing in f, so every feasible grid point precedes any excessive point. Evaluate exp(x) with its nonnegative Taylor sum, and bound the omitted tail by its first term divided by 1−x/(n+2), since successive ratios then decrease. Propagating lower/upper rational values through positive operations preserves containment. The lower and upper approximants are also nondecreasing, so the certified thresholds can be searched independently. An unresolved precision case remains explicitly between the two thresholds.

An independent high-precision Decimal direct integration checks 120 scenario values, and the zero-acceleration example independently gives a threshold at exactly 2.500. This fixed-cell model builds on the source-backed nominal stress framework of [TetherSegments](https://github.com/mitty93-lang/TheRiversEra/tree/98af8da91064f773a30ffcac2c6b6b2374773565/projects/tethersegments); inputs are original illustrative values, not an Earth-to-GEO performance claim.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
