# FluxChron v0.1.0

FluxChron reviews archived geomagnetic activity without manually combining eight three-hour readings per day. It helps geophysics students and research data stewards analyze historic Kp threshold periods, identify missing or preliminary data, and reconcile an independent published daily Ap field with the eight supplied ap values.

```sh
python -B fluxchron.py gfz-may2024.csv 2024-05-09 2024-05-14
python -B import_gfz.py Kp_ap_Ap_SN_F107_since_1932.txt 2024-05-09 2024-05-14 > local.csv
python -B -m unittest -v
```

Requires Python 3.10+. The importer extracts geomagnetic fields only; the review command accepts a CSV from the importer and reports an input digest, reviewed UTC days, missing intervals, daily Ap mismatches, and contiguous three-hour threshold episodes. The default threshold is Kp 5; use a GFZ decimal scale value such as `--threshold 6.333`. Missing periods break episodes. Reported endpoint times denote interval starts; these are retrospective threshold groups, not alerts or forecasts.

Two authentic GFZ intervals are included. The May 2024 example shows a 13-interval Kp ≥5 episode beginning May 10 at 15:00 UTC with peak Kp 9, and all six daily Ap entries reconcile. The September 1957 benchmark independently compares the contemporary US National Bureau of Standards printed September 13 record: maximum 9− (8.667) and daily Ap 160. Exact upstream combined endpoint was 5,517,871 bytes with SHA-256 `53f1ef07339405d74a116d9f19c75104d8ce933855522bf298bdea71187b22d6`. It is a rolling dataset; packaged CSVs contain only the CC BY geomagnetic projection.

Primary data: Matzka, J., Bronkalla, O., Tornow, K., Elger, K., and Stolle, C. (2021), Geomagnetic Kp index, GFZ Data Services, [DOI 10.5880/Kp.0001](https://doi.org/10.5880/Kp.0001), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Projected CSV formatting and selected dates are changes; no geomagnetic values were edited. [Source file](https://www-app3.gfz-potsdam.de/kp_index/Kp_ap_Ap_SN_F107_since_1932.txt) · [Format and rights](https://kp.gfz.de/app/format/Kp_ap_Ap_SN_F107_format.txt) · [1957 printed control](https://nvlpubs.nist.gov/nistpubs/Legacy/crpl-f-b/crpl-f-b159.pdf#page=54). The archive does not redistribute sunspot or radio flux fields.

Software created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the code license; GFZ records retain separate CC BY 4.0 terms.
