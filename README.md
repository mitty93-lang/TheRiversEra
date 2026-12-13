# The Rivers Era

[Public failure ledger](FAILURE-LEDGER.md)

**Latest release:** [CalibraWeft v0.1.0](releases/RE-METROL-001/v0.1.0/README.md) combines measurement uncertainty from repeat readings, tolerances and correlated errors. [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/52c81e29300ed6bb4b6c45a4ad3957abb434a1db/releases/RE-METROL-001/CalibraWeft-v0.1.0.zip).

[Project directory](#project-directory) · [Research roadmap](docs/research-tracks.md) · [Full release history and checksums](publication/index.json)

![The Rivers Era: Applied research and engineering](assets/rivers-era.svg)

The Rivers Era is Synthicsoft Labs’ public engineering programme for ambitious technologies. Each project starts with a question that can be tested and publishes the calculations, code, or data behind the answer. Results that rule out an approach are as useful as results that support one.

## Project directory

| Project | What you can use | Evidence | Latest release |
| --- | --- | --- | --- |
| [TetherForge](projects/tetherforge/README.md) | An Earth space-elevator tether calculator for comparing material strength, density and taper | Analytic model checked against numerical integration | [v0.1.0](releases/RE-SPACE-001/v0.1.0/README.md) · [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/d0c3d14101aefba9e2d3eb791e46181e429481b4/releases/RE-SPACE-001/TetherForge-v0.1.0.zip) |
| [SunLedger](projects/sunledger/README.md) | Calculates orbital eclipse, sunlight and collector energy. At 400 km and zero beta angle, 61.0% of an orbit is sunlit. | 13 package tests | [v0.1.0](releases/RE-SPACE-002/v0.1.0/README.md) · [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/142fd8891f3134acd68181b61bb9b8f7ab7e9325/releases/RE-SPACE-002/SunLedger-v0.1.0.zip) |
| [SwitchDraft](projects/switchdraft/README.md) | Creates an editable code draft from keyboard-only scanning; requires explicit approval before emitting text and never executes drafts. | 9 package tests | [v0.1.0](releases/RE-ACCESS-001/v0.1.0/README.md) · [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/3cdead1a9daa23f0c52042eaef5399127fbe5976/releases/RE-ACCESS-001/SwitchDraft-v0.1.0.zip) |
| [StateRelay](projects/staterelay/README.md) | Simulates all four quantum-state teleportation branches and reports ideal and noisy fidelity. | 5 package tests | [v0.1.0](releases/RE-QUANTUM-001/v0.1.0/README.md) · [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/19a439b9e0eda6cc7663068619f44ef684c29a7e/releases/RE-QUANTUM-001/StateRelay-v0.1.0.zip) |
| [CycleSNR](projects/cyclesnr/README.md) | Scores departures from phase-aligned reference traces; qualified on 2,205 measured hydraulic instrument cycles. | 8 package tests | [v0.1.0](releases/RE-SIGNAL-001/v0.1.0/README.md) · [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/91b592ce11eaa8fbb35c5c0d6af30886afc018ac/releases/RE-SIGNAL-001/CycleSNR-v0.1.0.zip) |
| [HabitatWater](projects/habitatwater/README.md) | Models habitat potable-water reserve, conservation, delivery and recovery outages. | 12 package tests | [v0.1.0](releases/RE-HABITAT-001/v0.1.0/README.md) · [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/4a3c8bcb788df4345b41780250220c14aa28ed9a/releases/RE-HABITAT-001/HabitatWater-v0.1.0.zip) |
| [HomeGrid Replay](projects/homegrid/README.md) | Replays household battery dispatch and identifies energy shortfall under explicit reserve and efficiency assumptions. | 8 package tests | [v0.1.0](releases/RE-GRID-001/v0.1.0/README.md) · [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/1fa8493adbf47c9fe876dd44ebcaf22c36b0391d/releases/RE-GRID-001/HomeGridReplay-v0.1.0.zip) |
| [AirLoop Planner](projects/airloop-planner/README.md) | Models indoor CO₂ dilution under baseline and staged airflow with identical occupancy. | 12 package tests | [v0.1.0](releases/RE-BUILD-001/v0.1.0/README.md) · [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/7ed0442dfb51ac374c5c2dfbc1ac89ec9776f206/releases/RE-BUILD-001/AirLoopPlanner-v0.1.0.zip) |
| [OrbitClock](projects/orbitclock/README.md) | Calculates orbital clock rate shifts and compares them against a published GPS benchmark. | 6 package tests | [v0.1.0](releases/RE-SPACE-003/v0.1.0/README.md) · [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/7ed0442dfb51ac374c5c2dfbc1ac89ec9776f206/releases/RE-SPACE-003/OrbitClock-v0.1.0.zip) |
| [DriftGate](projects/driftgate/README.md) | Estimates clock offset and drift from paired observations and reports outliers. | 10 package tests | [v0.1.0](releases/RE-TIME-001/v0.1.0/README.md) · [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/7ed0442dfb51ac374c5c2dfbc1ac89ec9776f206/releases/RE-TIME-001/DriftGate-v0.1.0.zip) |
| [SpectraPin](projects/spectrapin/README.md) | Calibrates spectrometer pixels against published neon wavelengths and reports holdout error. | 11 package tests | [v0.1.0](releases/RE-OPTIC-001/v0.1.0/README.md) · [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/7ed0442dfb51ac374c5c2dfbc1ac89ec9776f206/releases/RE-OPTIC-001/SpectraPin-v0.1.0.zip) |
| [HeatBuffer](projects/heatbuffer/README.md) | Replays phase-change energy storage and checks the charge/discharge balance. | 8 package tests | [v0.1.0](releases/RE-THERM-001/v0.1.0/README.md) · [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/7ed0442dfb51ac374c5c2dfbc1ac89ec9776f206/releases/RE-THERM-001/HeatBuffer-v0.1.0.zip) |
| [RoofReserve](projects/roofreserve/README.md) | Replays non-potable roof runoff, tank reserve, overflow and supplied demand. | 10 package tests | [v0.1.0](releases/RE-WATER-001/v0.1.0/README.md) · [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/7ed0442dfb51ac374c5c2dfbc1ac89ec9776f206/releases/RE-WATER-001/RoofReserve-v0.1.0.zip) |
| [ShadeYield](projects/shadeyield/README.md) | Computes finite-width passive overhang shade and direct window solar gain. | 10 package tests | [v0.1.0](releases/RE-BUILD-002/v0.1.0/README.md) · [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/7ed0442dfb51ac374c5c2dfbc1ac89ec9776f206/releases/RE-BUILD-002/ShadeYield-v0.1.0.zip) |
| [ChannelGauge](projects/channelgauge/README.md) | Calculates trapezoidal open-channel depth, discharge and Froude number, with numerical checks against FHWA HDS-4 examples. | 10 package tests | [v0.1.0](releases/RE-HYDRO-001/v0.1.0/README.md) · [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/b54e55892e969601fc6ac917675410a0eb2898c4/releases/RE-HYDRO-001/ChannelGauge-v0.1.0.zip) |
| [ContrastWeave](projects/contrastweave/README.md) | Checks sRGB foreground and background pairings across themes against unrounded WCAG 2.2 contrast limits. | 10 package tests | [v0.1.0](releases/RE-ACCESS-002/v0.1.0/README.md) · [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/1aa7289553418f7bf06d814f01be572edf28bf0b/releases/RE-ACCESS-002/ContrastWeave-v0.1.0.zip) |
| [FlexEigen](projects/flexeigen/README.md) | Calculates uniform cantilever bending modes and static tip deflection, with independent eigenvalue and load-integration checks. | 10 package tests | [v0.1.0](releases/RE-MECH-001/v0.1.0/README.md) · [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/4fa0f66d3d6f77a8ffd93b931b08667049273c30/releases/RE-MECH-001/FlexEigen-v0.1.0.zip) |
| [ReverbBudget](projects/reverbbudget/README.md) | Estimates band-specific reverberation and the least modeled treatment area needed for declared targets. | 10 package tests | [v0.1.0](releases/RE-ACOUSTIC-001/v0.1.0/README.md) · [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/a62ea95144ae21ca040862b0f8560372ae7ba1d9/releases/RE-ACOUSTIC-001/ReverbBudget-v0.1.0.zip) |
| [CuePace](projects/cuepace/README.md) | Audits WebVTT caption pacing, line length, duration, and overlap offline. | 11 package tests | [v0.1.0](releases/RE-ACCESS-003/v0.1.0/README.md) · [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/6b218a34fcd90198cea17baeb8d828381d856bf1/releases/RE-ACCESS-003/CuePace-v0.1.0.zip) |
| [RecallGarden](projects/recallgarden/README.md) | Schedules as many fixed-length review sessions as fit and shows why others do not. | 12 package tests | [v0.1.0](releases/RE-LEARN-001/v0.1.0/README.md) · [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/46598bcf70b8285febb088daac42ba59acea9d67/releases/RE-LEARN-001/RecallGarden-v0.1.0.zip) |
| [ChartTeller](projects/chartteller/README.md) | Builds an accessible table and factual descriptions from dated chart data. | 12 package tests | [v0.1.0](releases/RE-ACCESS-004/v0.1.0/README.md) · [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/8b45e419107e177d33fc25a371de45f9095990ac/releases/RE-ACCESS-004/ChartTeller-v0.1.0.zip) |
| [GradeLens](projects/gradelens/README.md) | Computes weighted grades and the exact score needed on one planned assignment. | 12 package tests | [v0.1.0](releases/RE-LEARN-002/v0.1.0/README.md) · [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/9232b1a47b1dbcaec4aa2d667552c4c040ad0293/releases/RE-LEARN-002/GradeLens-v0.1.0.zip) |
| [SampleSlate](projects/sampleslate/README.md) | Selects a reproducible sample from a local roster and reports exact group quotas. | 11 package tests | [v0.1.0](releases/RE-STATS-001/v0.1.0/README.md) · [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/fb4b77df18f0fea7d21837d6971c77c9bb3af8ee/releases/RE-STATS-001/SampleSlate-v0.1.0.zip) |
| [PageNest](projects/pagenest/README.md) | Plans the left and right page positions of folded booklet sheets and checks existing layouts. | 11 package tests | [v0.1.0](releases/RE-LAYOUT-001/v0.1.0/README.md) · [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/ea0e728f4df4b1bb8be15e03575a9b6cd7c3006d/releases/RE-LAYOUT-001/PageNest-v0.1.0.zip) |
| [CalibraWeft](projects/calibraweft/README.md) | Combines measurement uncertainty from repeat readings, tolerances and correlated errors. | 11 package tests; NIST result and covariance check | [v0.1.0](releases/RE-METROL-001/v0.1.0/README.md) · [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/52c81e29300ed6bb4b6c45a4ad3957abb434a1db/releases/RE-METROL-001/CalibraWeft-v0.1.0.zip) |

## First result: how much taper?

In the idealized rotating-Earth model, an equatorial tether needs a top cross-section about 57 billion times larger than its base with T1100G, and 205 billion times larger with Zylon HM to sustain its own weight under the chosen factor of two. Both results exceed the illustrative **1,000×** taper cap. This comparison screens material assumptions; it is not a design for a working space elevator.

[![Published TetherForge results: log-scale taper rises above ten orders of magnitude at geostationary altitude for both fibers.](assets/tetherforge-taper.svg)](projects/tetherforge/README.md)

[See the material sources, equations and reproduction steps.](releases/RE-SPACE-001/v0.1.0/README.md)

## Explore the programme

- [Research tracks](docs/research-tracks.md): space structures, noninvasive neural interfaces, accessibility and thought-to-code, distributed solar collection, and quantum information.
- [Research and evidence](docs/research-method.md): what a result establishes, how it gets checked, and what a release includes.
- [Release index](publication/index.json): artifacts, versions and checksums.
- [Contribute](CONTRIBUTING.md): reproduce a result, report a discrepancy, or propose a measurable question.

## Attribution

Created by **Adam Joseph Rivers**, CEO & Founder, [Synthicsoft Labs LLC](https://synthicsoftlabs.com/). Engineering assistance: Clueweld. Original source and diagrams are MIT; links to external sources retain their own terms. See [LICENSE](LICENSE), [NOTICE](NOTICE), and [citation metadata](CITATION.cff).
