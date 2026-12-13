# MineralBand v0.1.0

MineralBand converts existing calcium and magnesium lab measurements to water hardness in milligrams per liter as calcium carbonate. Below-limit observations remain ranges instead of being rewritten as zero or half the reporting limit. The worksheet shows every hardness class the range reaches.

Use it in environmental science, watershed monitoring and lab-export review. This is a two-ion estimate, not a substitute for assays covering additional constituents, and it does not assess drinking-water safety or prescribe treatment.

## Run

Python 3.10+; no dependencies, network or physical tests. CSV columns are `sample,calcium_mg_L,magnesium_mg_L,alkalinity_as_CaCO3_mg_L`. Enter exact reported concentrations in mg/L or put `<N` for [0,N) on calcium and magnesium. Optional alkalinity must be a quantified value in mg/L **as CaCO₃**, not raw bicarbonate. When supplied, the worksheet reports carbonate and noncarbonate hardness ranges separately; extrema of individual components need not occur together.

```sh
python mineralband.py example.csv
python -m unittest -v
python package.py /tmp/MineralBand.zip
```

The illustrative file has a sample with 23 mg/L calcium and magnesium below 5 mg/L. The result is [57.431,78.021) mg/L as CaCO₃, spanning soft and moderately hard. Decisions use exact values at cutoffs 60, 120 and 180, with equality in the lower class. This explicitly fills fractional gaps in the shorthand whole-number descriptions. The worksheet adds no extra measurement uncertainty to exact reported inputs.

## Sources and checks

- [USGS Scientific Investigations Report 2006–5245, conversion factors](https://pubs.usgs.gov/sir/2006/5245/pdf/sir20065245.pdf#page=10): 2.497 × calcium + 4.118 × magnesium.
- [USGS Report 2010–5024, Appendix 7](https://pubs.usgs.gov/sir/2010/5024/pdf/sir20105024_appendixes.pdf#page=23) derives equivalent weights. A separate mmol-based check comes within 0.02 mg/L of two moles CaCO₃ equivalents per 1000 L.
- [USGS hardness classification](https://www.usgs.gov/water-science-school/science/hardness-water) sets general class cutoffs. [USGS Water-Supply Paper 1473](https://pubs.usgs.gov/wsp/1473/report.pdf#page=240) describes hardness and alkalinity.
- Tests cover exact cutoffs, independent equivalents, reporting-limit ranges, mass conservation, and malformed rows.

MIT source makes input and calculation rules reproducible.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
