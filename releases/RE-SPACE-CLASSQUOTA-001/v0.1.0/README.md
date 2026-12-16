# ClassQuota v0.1.0

What is the value of learning part, rather than all, of the next orbit’s electrical generation profile before scheduling elective work? ClassQuota advances The Rivers Era’s orbital energy and storage programme from CommonQuota (no observation) and AdaptQuota (complete profile observation) to an exact comparison with a known coarse signal.

The signal identifies a caller-declared group of possible profiles, not the exact member. The scheduler selects one whole-orbit menu for that group and must preserve mandatory load, battery rates, charge retention, reserve and electrical conversion limits for every group member. A quota is required at the end of the orbit, and named slots can impose earlier credit deadlines. Classes and profiles may recur in arbitrary order. There is no forecast, probabilistic assumption, in-orbit intervention or hardware qualification.

## Results

The zero-storage witness guarantees exactly **2 / 6 / 14 reward points** without an observation, with the partial signal, and with full profile knowledge. The first-slot credit deadline applies to all three methods. Under partial information the unknown members of one class share the same schedule, so the full-information point cannot be claimed as partially observed performance.

A separate four-window illustration uses 55 minutes of sunlight and 35 of eclipse from the historical NASA record [Nickel-Hydrogen Battery Cell Life Test Program Update for the International Space Station](https://ntrs.nasa.gov/citations/20050192330). Only timing is sourced from NASA; individual phase boundaries, power, store, retention, menus, deadlines, and class labels are declared synthetic sensitivity inputs. With one calibration credit due by the end of sunlight, all three policies earn exactly **18 reward points**, showing that more profile information need not improve the constrained result. These are not ISS commands, flight loads, or equipment recommendations.

## Method

Filter each candidate menu against cumulative prefix deadlines and final quotas. For each trial reward and stored-energy grid point, a class's terminating reserve is the best, across qualified menus, of the minimum terminal reserve across the class members; any failing member makes that menu ineligible there. A common starting stock that the chosen menu returns or exceeds for every class certifies repeatability. Monotone energy updates then preserve that stock under arbitrary sequences. Conversely, the minimum reachable stock of an invariant set in the finite grid game must have one feasible action for each class returning to that set; at that minimum it satisfies the same criterion.

Rounding performed after each slot gives pessimistic and optimistic finite games. As positive carryover and the clipped energy map are monotone, downward rounding certifies the listed policy and upward rounding gives an outer reward bound. Equal endpoints certify the optimum under the declared model; differing endpoints report a sensitivity interval. Fixed, partial, and full use the same menus, deadlines, physical assumptions and grid.

## Reproduce

Python 3.10+; standard library only. Run `python -I classquota.py EXAMPLE.json`, then `python -I classquota.py NASA-TIMING.json` and `python -B -m unittest -v`. Inputs follow CommonQuota plus a complete `observation_classes` mapping from profile ID to signal label and a `deadline_quotas` object from slot ID to minimum cumulative named credit. Outputs report each mode’s lower and upper reward, or why it could not be certified, and its per-class lower-witness menu and terminal energy. The independent exact feasibility oracle eliminates losing states using direct chronological energy updates. Six tests cover 2,187 portfolio cases (6,561 policy-mode comparisons), a separate fractional-state reference, strict information gain, the NASA-timing no-gain control, deadlines, bad observation maps, and the isolated CLI.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Original work and preserved MIT-licensed numerical dependencies.
