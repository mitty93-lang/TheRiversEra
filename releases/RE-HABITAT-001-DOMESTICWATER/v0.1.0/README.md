# DomesticWater Historical Ledger v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
The Rivers Era · RE-HABITAT-001 · retrospective civilian aggregate evidence.

## Research question and lineage
The existing HabitatWater Workbook examines modeled closed-loop habitat volume ledgers, recovery/outage and supply scenarios with assumed demand. This separate historical research study asks whether published national aggregate residential water use changed differently from population between 2010 and 2015, and what two-factor arithmetic explains that difference. It does not introduce another tank model or use national residential figures as individual habitat demand. The two-year comparative accounting is not a forecast, causal explanation, current policy recommendation, physiological need, water quality or actual engineering design. No tank sizes, treatment, operational controls, biological methods, real individual records, actual human experiments or flight requirements.

## Primary historical evidence
USGS Circular 1441 (2018), Dieter et al., [Estimated use of water in the United States in 2015](https://pubs.usgs.gov/publication/cir1441), DOI [10.3133/cir1441](https://doi.org/10.3133/cir1441). The report's national population estimates are 312.6 and 325.0 million for 2010 and 2015; [printed p54](https://pubs.usgs.gov/circ/1441/circ1441.pdf#page=62) gives combined domestic use 27.3 and 26.6 billion US gal/day; [printed p22](https://pubs.usgs.gov/circ/1441/circ1441.pdf#page=30) gives corresponding published per-capita estimates 87 and 82 US gal/person/day. Combined domestic use includes public-supply deliveries and self-supplied domestic withdrawals for indoor and outdoor residential use. These rounded national estimates are not per-person drinking-water intake or a household measurement. The official p54 narrative also gives a decrease of approximately 0.75 billion gal/day; subtraction of the displayed rounded endpoints is -0.7, not the original unrounded estimate. This study intentionally reconstructs only the displayed rounded figures.

USGS official pages retrieved through search evidence. Direct PDF byte retrieval returned HTTP403; the package contains a manually transcribed six-number source record, not the report PDF. See PROVENANCE.md for exact retrieval scope, source references and pin. Raw county/state data are not included. NIST definitions yield 3.785411784 L per US gallon (231 cubic inches, exact 2.54 cm/in, 1000 cm³/L); see provenance. Conversion arithmetic is exact but does not add precision to the observations.

## Reproduce
Python 3.10+ standard library only; extract locally:
~~~sh
python -B study.py report USGS-NATIONAL-2010-2015.json
python -B study.py export USGS-NATIONAL-2010-2015.json study.zip
python -B study.py verify USGS-NATIONAL-2010-2015.json study.zip
~~~
Input must be the exact bundled source transcription, including whitespace; its SHA-256 is pinned in study.py. No alternate local geography, dates, household/infrastructure inputs or model fitting. Fresh local ZIP only, no overwrite; verify reconstructs bytes and compares exactly. Regular local input and archive files, no symlink, source <=64 KiB and packet <=8 MiB before creation. Same Python/ZIP implementation recommended for byte-exact recreation. Report stdout JSON, export/verify stdout ZIP digest, exit0 success,2 malformed/mismatch. Source hash indicates exact transcription, not authentication of raw report.

## Model and units
For each year let P be population in millions of persons, Q combined domestic use in billion US gal/day, r=1000Q/P in US gal/person/day. The aggregate identity Q=P*r/1000 uses the exact isolated native HabitatWater multiplication statement (only ordinary product arithmetic). Denote 2010 and 2015 by 0 and 1. Compute two arithmetic orderings:
- Population-first: population component (P1*r0/1000)-Q0, then rate component Q1-(P1*r0/1000).
- Rate-first: rate component (P0*r1/1000)-Q0, then population component Q1-(P0*r1/1000).
- Average both respective components. Their sum must equal Q1-Q0 exactly. The two cross-products are purely mathematical historical comparisons, not alternative system operating scenarios or a causal attribution.

All arithmetic uses exact rational values from printed decimal figures. In modeled rounding sensitivity, treat each one-decimal printed P and Q as a closed ±0.05 interval in respective units, and each whole published r as ±0.5 GPCD. This is an explicitly assumed nearest-rounding envelope, not a measured error distribution, statistical confidence interval or statement about source uncertainty. Ratio endpoints derive from positive denominator monotonicity; year-to-year difference intervals derive by subtracting opposite interval endpoints. Evaluate 16 endpoint combinations for the two component values; reported observed component ranges are only those endpoint combinations, not a global extremum claim. Check whether reconstructed per-capita intervals overlap published whole-rate rounding bands. 

## Result
Implied rounded-input per-capita rates approximately 87.332 and 81.846 US gal/person/day; domestic total approximately -2.564%, inferred per-capita -6.282% change. The symmetric accounting allocates approximately +1.049 billion gal/day to population term, -1.749 billion gal/day to rate term, reconciling exactly to -0.7 billion gal/day. Conditional on assumed printed rounding, total difference interval [-0.8,-0.6] billion gal/day and implied per-capita difference approximately [-5.826,-5.146] GPCD; both negative even under those rounding envelopes. These are descriptive arithmetic relationships for published aggregates, not why water use changed or recommendations for actual systems.

## Report
Source JSON retains source links/printed numbers. report.json contains schema,credit,source_sha256,source,rows (year, population, total, published/implied GPCD, implied L/person/day, population/total/implied-rate and published-rate rounding intervals and intersection booleans), liters_per_us_gallon, arithmetic_decomposition_billion_gal_day (two path components/cross-products, average components and total difference; all values in billion US gal/day), total_change_pct,implied_rate_change_pct,rounding_total_change_interval,rounding_rate_change_interval,decline_robust_to_printed_rounding,corner_count,corner_component_observed_ranges,corner_scope,scope. Numeric exact rationals appear as reduced strings; illustrative rounded decimals above are for reading, not replacement. Export includes exact source, report.json, summary.csv and SHA256SUMS (three payload hashes). No external input fetching or operational function.

## Qualification and rights
Four assertion-enabled native tests: source/actual official printed values and independent direct algebra; 256 abstract rational identity cases plus all16 rounding endpoint comparisons, source pin/tampered packet/no overwrite/symlink/size guard, actual CLI. Original HabitatWater source mathematical product assignment only, original MIT/NOTICE and canonical attribution retained, public USGS and NIST facts cited. No original model, actual hardware data, raw source report or full parent. See PROVENANCE.md.
