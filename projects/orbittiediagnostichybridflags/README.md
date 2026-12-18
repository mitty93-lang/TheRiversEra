# OrbitTieDiagnosticHybridFlags v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

A timing flag can arrive with the wrong value or arrive visibly missing. Those failure modes leave different evidence: the missing flag identifies its own position; the wrong bit does not. A controller deciding whether a previously deferred check can still finish before expiry must handle both without using information from future positions.

The benchmark holds the earlier three 12-tick schedules, diagnostic outcomes, three-inspection limit, two recall limit and age-seven completion rule fixed. Four flags after advances 1, 2, 3 and 5, with thresholds 3, 2, 3, 3, preserve all 76 of 720 orders workable when the timetable is known, even when one report is wrong and one other report is visibly missing along a realized path. Holding the same four positions but using threshold 3 everywhere preserves 72, also the blind baseline; the earlier three fixed-threshold flags and a separate late fourth-flag design likewise preserve 72 under joint faults. Each of these four designs preserves all 76 if just one of the two fault types occurs.

In the successful design the first two schedules have codeword 0110 and the third 1001. This makes four separating coordinates between the two classes; one erased and one wrong coordinate cannot make the complete reports compatible with both classes. Complete-codeword separation alone does not imply a causal policy; the solver and tests explicitly check each observation as it arrives, as well as timed recall completion. This is a four-design comparison on a synthetic finite workload, not a claim that no other design works.

The solver propagates candidate schedules with two residual budgets and checks each surviving scenario's time-to-completion. An independent literal row-and-age oracle recomputes fault counts from whole observed prefixes and independently ages pending inspections. It verifies all 720 informed eligibility classifications, then 912 order/design/fault combinations and a separating witness. Run `python -m unittest -v`, or `python diagnostic_hybrid_flags.py` for the tables. MIT.

[Predecessor: FlagRedundancy exact source](https://github.com/mitty93-lang/TheRiversEra/tree/bb2799f334e6de83b047db1512193da33cce6788/releases/RE-SPACE-ORBITTIEDIAGNOSTICFLAGREDUNDANCY-001/v0.1.0).

[Download immutable ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/6417e253b0851a7e03067263aaca29a5d4486078/releases/RE-SPACE-ORBITTIEDIAGNOSTICHYBRIDFLAGS-001/OrbitTieDiagnosticHybridFlags-v0.1.0.zip).
