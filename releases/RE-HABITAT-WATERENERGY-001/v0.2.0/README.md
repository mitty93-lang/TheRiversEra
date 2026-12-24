# WaterEnergy Scenario Workbook v0.2.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## About
WaterEnergy is a classroom resource-accounting application in the Rivers Era closed-loop habitat research programme. The original workbook enumerates a finite fictional liquid-recovery calendar together with day-scale energy balances. This integrated version compares up to six fictional profiles, preserves each original native result, counts the feasible joint calendars, and determines whether a single fixed calendar works in every supplied profile. It shows the resulting daily liquid and energy accounting trails for each example. This is an exercise in coupled finite numerical resource constraints, not an operating plan for a habitat or water treatment system.

## Quick start
Extract the ZIP. Python 3.10+, standard library:
```
python scenario_workbook.py workbook-example.json
python -B -m unittest -v
```
The example compares two invented five-day generation profiles. It reports separate scenario results, count of common feasible calendars, and a chosen common calendar only when every modeled profile supports it. See WORKBOOK-EXPECTED.json for exact JSON.

## Inputs and output
Supply scenarios as 1–6 objects with unique short name and model. Each model has the existing WaterEnergy fields and a common 1–10 day horizon. Use numeric strings and integers as described in LEGACY-README.md; the model uses exact engineering-accounting fractions where applicable and the original high-precision decimal resource ledger. The model tests each binary calendar under the original rules. A common calendar must meet every specified fictional reserve rule; ties minimize modeled active days, then maximize the worst terminal energy, then sort by calendar. If none exists the result is null, with individual feasibility counts preserved. Daily trails are provided only for the selected common feasible calendar. Inputs are bounded, local and fictional; invalid input exits 2. No real equipment, control, water chemistry, treatment, potable-water or habitat safety qualification.

The original single-profile CLI is `python waterenergy.py EXAMPLE.json`. Its package and native source remain byte-identical. 
## Reproducibility
Run `sha256sum -c SHA256SUMS`, unit tests and `python package.py ../rebuilt.zip`. Five integrated tests include 16 two-profile fictional cases, 256 common candidate calendars and 512 independently evaluated profile paths. The original independent native binary-control test is preserved. Exact source provenance and credit appear below.
First-party custom attribution grant: LICENSE-SYNTHICSOFT-ATTRIBUTION. Original MIT license and notice retained.
