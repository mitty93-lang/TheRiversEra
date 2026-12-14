# SubgroupGuard v0.1.0

SubgroupGuard helps process engineers and quality-control students review production samples against a frozen baseline. It learns limits from explicitly marked baseline groups, then screens later group means and ranges without mixing review values back into the baseline. The result names the groups and reasons that need investigation.

```sh
python -B subgroupguard.py wafer-groups.csv
python -B -m unittest discover -v
```

Use a `phase,group,value` CSV. Keep rows from each group together, choose equal groups of 2–10 measurements, and place at least five `baseline` groups ahead of all `review` groups. The five-group input floor is intended for teaching and small audits, not a recommendation for production qualification. The `--require-zero-signals` switch writes the report and exits 1 if a group breaches a limit; malformed input exits 2. The SHA-256 binds the exact source CSV. The [NIST Engineering Statistics Handbook](https://itl.nist.gov/div898/handbook/pmc/section3/pmc321.htm) provides the fixed-size X-bar and R chart factors; comparisons use exact arithmetic on the published decimal factors.

The authentic [NIST CCXBAR.DAT wafer-thickness benchmark](https://www.itl.nist.gov/div898/software/dataplot/data/CCXBAR.DAT) comprises 20 numbered day groups with five readings each. For the included replay, the first 12 days establish the baseline and the next eight are held out. The upper mean limit is 24.417875 and the upper range limit is 3.260625 in the original data units. Days 18, 19 and 20 exceed both. A separate Decimal calculation checks the numbers and a deliberate holdout modification leaves the baseline unchanged.

A control-limit breach is a signal to investigate, not a product specification failure or proof of a particular cause. This is a historical replay tool with fixed X-bar/R rules; it does not issue production approvals or estimate capability.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT code; NIST/ITL Dataplot credited for the retained benchmark. The derived CSV only adds phase labels and rearranges the measured fields.
