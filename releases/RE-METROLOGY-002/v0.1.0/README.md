# ConstantLock v0.1.0

ConstantLock gives scientific software maintainers a reviewable lockfile for the physical constants their models use. It pins named quantities, exact printed values, units, uncertainty, and the full source-table hash. When a team upgrades the NIST CODATA reference it can see precisely which pinned inputs changed before rerunning or publishing a model. The audit is offline and can be used as a CI release gate.

```sh
python -B constantlock.py lock codata-2018.txt 'Planck constant' 'electron mass' > my-lock.json
python -B constantlock.py audit my-lock.json codata-2022.txt --require-pins
python -B constantlock.py audit example-lock.json codata-2022.txt
python -B -m unittest discover -v
```

Pass exact NIST quantity names. The lock records decimal values as strings rather than binary floats. A mathematically exact constant may be printed with an ellipsis: ConstantLock separately records that truncation and does not present its printed prefix as an exact finite decimal. A match means printed values and associated fields match; it does not mean underlying estimates are statistically interchangeable. Numeric deltas are omitted across unit changes and truncated values. No unit conversion, covariance or significance analysis is performed.

`--require-pins` exits 1 on changed or missing selected quantities. `--require-source` also lets a published workflow demand the exact original source bytes. Both still write a readable report to stdout; malformed inputs exit 2. A model can distinguish source-vintage change from a relevant model-parameter change.

This release retains the full authentic [2018 CODATA ASCII archive](https://physics.nist.gov/cuu/Constants/ArchiveASCII/allascii_2018.txt) and [2022 NIST CODATA ASCII listing](https://physics.nist.gov/cuu/Constants/Table/allascii.txt), both credited to CODATA and NIST. The example pins six constants; four matched and two changed. The 2022 electron mass rose by 1.24 × 10⁻³⁹ kg and the fine-structure constant fell by 5 × 10⁻¹² in their published numbers. The exact Planck constant and speed of light matched. These are comparisons of published values, not physical claims of time drift.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT applies to original code. NIST and CODATA are credited for the published listings and do not endorse this tool.
