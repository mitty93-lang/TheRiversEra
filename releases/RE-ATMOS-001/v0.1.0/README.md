# CarbonProof v0.1.0

CarbonProof is an offline release check for climate educators, data editors and research pipelines that republish annual atmospheric CO₂ growth. Give it the two saved NOAA Mauna Loa exports. It reconstructs each annual value from its exact source months, checks it against the agency's separate annual series, and produces a SHA-256-bound JSON receipt with every supporting month. A partial update, changed release value or missing annual row shows up explicitly instead of becoming a plausible-looking annual number.

```sh
python -B carbonproof.py co2_mm_mlo.csv co2_gr_mlo.csv 1959 2025 --require-match
python -B -m unittest discover -v
```

The [NOAA GML method](https://gml.noaa.gov/ccgg/trends/gr.html) compares two November–February means bracketing consecutive January boundaries, using the published deseasonalized monthly values. CarbonProof computes in exact fractions and uses a 0.015 ppm/year default rounding allowance for printed inputs; it preserves the separately reported annual uncertainty rather than interpreting the tolerance as statistical confidence. It distinguishes a missing month from a complete span with no annual publication, and retains NOAA's interpolation and early Scripps coverage distinctions. The published temporary Maunakea observation period December 2022 through July 2023 is flagged at monthly resolution, with July marked as a transition month. Use `--observed-only` when an audit cannot accept historical unknown coverage or interpolated values. With `--require-match`, exit 1 means one or more requested years did not match; malformed input exits 2. This is a station-series reconstruction, not a global measurement, forecast, or inference about local exposure.

The included November 19, 2026 NOAA snapshots reproduce all 67 published growth values from 1959 to 2025 within the rounding allowance. For 2025, the retained monthly values yield 2.2275 versus the published 2.23 ppm/year. The exact source tables are [monthly](https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_mm_mlo.csv) and [annual growth](https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_gr_mlo.csv); these URLs may later serve newer snapshots. See the [NOAA GML data and credit page](https://gml.noaa.gov/ccgg/trends/data.html) for the combined record and published references. Sources: Xin Lan, Pieter Tans and Kirk W. Thoning, NOAA Global Monitoring Laboratory, with early data from C. David Keeling, Scripps Institution of Oceanography. The archive retains NOAA's original CSV headers and attribution.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT license for original code. NOAA and Scripps are not affiliated with this software.
