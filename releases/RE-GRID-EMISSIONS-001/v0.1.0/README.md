# GridCarbon v0.1.0

GridCarbon reconciles published electric-generation emissions rates against the underlying generation and carbon dioxide totals. It gives sustainability analysts, energy educators and data stewards a reproducible way to see why combining regions by electricity generated gives a different answer than averaging their rates.

```sh
python -B gridcarbon.py egrid2023-subregions.csv 2023
python -B gridcarbon.py egrid2023-subregions.csv 2023 --subregion RFCE --subregion CAMX
python -B -m unittest -v
```

Python 3.10+, standard library. Input is a saved eGRID subregion CSV projection: year, region code, annual generation in MWh, annual CO₂ in U.S. short tons, and published lb/MWh. Results show per-region recalculated rates, discrepancies, weighted and unweighted rates, and conversion to kg/MWh. Use only non-overlapping regions for the same year. These are historical annual production rates, not marginal emissions, consumption-based accounting, compliance certification or grid operations.

**Benchmark.** All 27 EPA eGRID 2023 subregions (revision 2) match the separately published EPA summary PDF when rounded to its reported one decimal place. The aggregate of 4,190,970,937.357 MWh and 1,607,676,335.942 short tons also matches EPA's separate national worksheet. The reconstructed generation-weighted 767.209489 lb/MWh matches the PDF's 767.2; the simple region average is 872.705786 lb/MWh. All tests run from the packaged official data projection and numeric comparison record. The workbook and summary are separate presentations of the same EPA data.

[Original EPA workbook](https://www.epa.gov/system/files/documents/2025-06/egrid2023_data_rev2.xlsx) · [EPA summary PDF, page 2](https://www.epa.gov/system/files/documents/2025-06/summary_tables_rev2.pdf#page=2) · [Technical guide](https://www.epa.gov/system/files/documents/2025-01/egrid2023_technical_guide.pdf). Workbook sheet `SRL23` columns `YEAR, SUBRGN, SRNGENAN, SRCO2AN, SRCO2RTA` are reproduced in the fixture. `SOURCE-BENCHMARK.json` identifies exact downloaded official bytes; the source workbook and PDF are not copied into the release. With openpyxl installed, run `python -B project_epa.py egrid2023_data_rev2.xlsx` to regenerate the CSV.

Software created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. EPA is credited for source data. See LICENSE and NOTICE.
