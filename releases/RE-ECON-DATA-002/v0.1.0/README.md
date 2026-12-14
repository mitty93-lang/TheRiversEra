# CurveWitness v0.1.0

CurveWitness helps economic data stewards verify that historical U.S. Treasury yield exports still agree after ingestion. It aligns CSV archive rows with the Treasury’s XML feed by published business date and maturity, compares percentages exactly, and reports dates, missing cells, tenor differences, and basis-point mismatches separately.

```sh
python -B curvewitness.py treasury-dec2024.csv treasury-dec2024.xml 2024-12-01 2024-12-31
python -B -m unittest -v
```

Python 3.10+; no dependencies, credentials or runtime network access. Use the Treasury's nominal **par yield curve** exports, not bill discount rates or real yields. Optional analysis intervals are expressed as inclusive ISO dates. The tool does not infer missing trading days; it reports dates present in one input only, and counts pairs missing in both. Missing values never compare as zero. JSON includes both input hashes; a difference is signed as CSV minus XML.

Benchmark: the complete December 2024 official XML export and byte-preserved December records from the official 1990–2024 CSV agreed on all 273 numeric fields across 21 dates and 13 maturities. A separately rendered official table confirmed all 13 Dec 31 values, including 4.58% for 10 years and 4.78% for 30 years. Injecting a one-basis-point difference triggers one exact mismatch. These are two export formats for the same publisher's measurements, not independent estimates.

[Official CSV](https://home.treasury.gov/system/files/276/yield-curve-rates-1990-2024.csv) · [December XML](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml?data=daily_treasury_yield_curve&field_tdr_date_value_month=202412) · [Rendered December table](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?field_tdr_date_value_month=202412&type=daily_treasury_yield_curve)

Source Treasury CSV: 555,456 bytes, SHA-256 `258a594eb64e9d21d9e8574b0b8580b0a5230dce56bb284ec6aa49a9a260897f`. The package includes the exact CSV header and December-only rows with original CRLF. The XML is complete, unmodified: 24,489 bytes, SHA-256 `4ba99c66c23b680cc513ff7803bcf903a613d8013072552a781e26286d275587`. Data source: U.S. Department of the Treasury.

Software created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
