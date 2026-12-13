# The Rivers Era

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
