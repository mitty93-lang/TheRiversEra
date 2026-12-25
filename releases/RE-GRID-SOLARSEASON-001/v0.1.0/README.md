# SolarSeason Ledger v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC · The Rivers Era

## Research question and contribution

A retrospective aggregate civilian electricity budget study using the actual final U.S. Energy Information Administration 2024 monthly utility-scale solar PV capacity factors, alongside fixed hypothetical AC accounting allocations. It demonstrates exact dimensional conservation and seasonal differences in a unit-normalized monthly reference, rather than designing storage capacity, reserve or power systems. This is an original analytical extension of HomeGrid Replay's pure conservation expression. It does not run the original operational simulator, derive sizing, procure equipment, recommend operation, compare hardware, or make forecasts. HomeGrid Workbook v0.2.0's interval uncertainty, capacity and deadline workflow remains separate.

## Data, assumptions and units

Source: EIA Electric Power Annual Table 4.8.B, October 21, 2026 edition, final 2024 monthly rows (see exact citations in PROVENANCE and data/sources.json). The twelve selected 2024 utility-scale PV fleet capacity factors from January through December are 13.4%, 18.6%, 21.8%, 26.3%, 29.0%, 31.6%, 30.3%, 29.7%, 25.4%, 23.1%, 16.2%, 13.8%. Time-adjusted fleet capacity values in MW are retained as source context, not multiplied into the hypothetical ledger. One arbitrary reference kW is used solely as a normalization constant; monthly reference energy G = reference kW × calendar hours × published dimensionless factor. The 2024 leap year has 8,784 hours, including February's 696 hours. Derived normalized energy units are kWh; the EIA fleet capacity, measured in MW, is not a residential installation specification.

The fixed hypothetical accounting labels per month are 40 kWh direct and 30 kWh assigned to an abstract round-trip conversion path. These are arbitrary paper allocations, not real energy demand, equipment specs or a schedule. Remaining reference energy is an unassigned accounting label, not measured curtailment or exported electricity. No intermonth carry, state-of-charge, time profile or capacity parameter. The 70% and 90% efficiency cases are hypothetical; 82% is the measured 2019 U.S. utility-scale battery fleet's average monthly round-trip efficiency, identified explicitly as a reference for illustration only. All cases compute returned label = 30 kWh × RTE, conversion loss = 30 kWh − returned label, unassigned = G − 70 kWh. Exact conservation G = direct + returned + loss + unassigned; independent native original floating arithmetic identity exercised with zero opening and closing stored labels, and new exact rational residual equals zero in every case. The input label is intermediate and is not double-counted in the conservation identity.

EIA's reported 2024 average of 865 kWh of retail electricity per residential customer per month is displayed as national aggregate context only; it does not enter any equation or suggest an equivalence between utility fleets and individual homes. Monthly aggregate figures cannot establish timing, availability, self-sufficiency or actual residential output.

## Findings from the frozen data

Reference energy totals 2,044.44 kWh for the arbitrary one-kW arithmetic normalizer across 8,784 hours, with high June (227.52 kWh) and low January (99.696 kWh). The exact normalized hours-weighted factor is 5679/24400 (fraction, about 23.2746%); this is not the published fleet-wide annual factor, which uses actual time-adjusted utility capacity weighting. Annual paper labels:

| Round-trip reference | Direct (kWh) | Conversion input (kWh) | Returned (kWh) | Loss (kWh) | Unassigned (kWh) |
|---|---:|---:|---:|---:|---:|
| 70%, hypothesis | 480 | 360 | 252 | 108 | 1204.44 |
| 82%, historical 2019 fleet reference | 480 | 360 | 295.2 | 64.8 | 1204.44 |
| 90%, hypothesis | 480 | 360 | 324 | 36 | 1204.44 |

These are transparent fixed arithmetic cases, not estimates of available monthly or intraday load supply, not an operational comparison of actual equipment. All 36 month-reference cases have exactly zero rational residual. Different fleet and residential statistics are not conflated. The dataset has one-decimal published factors; exact arithmetic on rounded published inputs does not improve physical measurement precision.

## Install and use

Python 3.10+ standard library; extract to local writable folder supporting hard links. No network or accounts needed. No user/site/array/battery parameters accepted; complete fixed historical study only.

    python -B study.py review
    python -B study.py build study.zip
    python -B study.py verify study.zip

Review prints machine-readable exact JSON. Build creates fresh deterministic ZIP containing report.json, monthly.csv (36 rows), report.txt, original selected EIA CSV, sources.json and SHA256SUMS. Human report is literal text. CSV/JSON all energy values are exact terminating decimal strings in kWh, factor and capacity units explicitly labeled; the nonterminating normalized hours-weighted factor is an exact rational string. Verify regenerates all bytes from frozen source data and selected native fragment. Existing output, symlink or changed data, malformed file or altered packet results in held exit 2, success 0. Replay requires compatible compression implementation. No actual printing/export beyond explicitly chosen local file.

## Reproducible qualification

    sha256sum -c SHA256SUMS
    python -B -m unittest -v
    python -OB -m unittest -v
    python -OB package.py rebuilt.zip

Independent reference uses integer milli-kWh calculations from all twelve actual published percentages and independent leap-year days, and integer conversion and conservation for all 36 month/rate cases. Annual sums, reference context separation, 15 additional pure conservation boundary checks; native CLI/transport and tamper, frozen source, strict manifest omission/nonregular guards. Canonical archive deterministic bytes preserved. No public publication in candidate.

## Rights and citations

Original HomeGrid pure conservation expression and MIT/NOTICE preserved, new study code canonical first-party attribution license. EIA selected numeric data are government public-domain factual observations with attribution; source and exact rights indicated separately, not covered by the new code license. See PROVENANCE.md and data/sources.json.
