# UniformTailPreferenceTicketUncertainStart v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

Suppose a planner selects a nominal ticket budget but actual launch may have one or two extra tickets; thereafter the budget grows in batches of three. With three quote regions, at target 30 percent and lower nominal bound 14, allowing one extra ticket means start at nominal 15. Allowing two extra tickets instead requires nominal 18, because nominal 15 could become actual 17 and fail. At the exact one-third target, any uncertainty spanning two consecutive launch sizes makes the promise impossible for three regions.

The possible increments are offset plus a whole number of strides. Confidence at a given remainder never decreases with later budgets, so retain only the smallest reachable increment for each increment residue. Offsets need only their first k values and stride steps one period k/gcd(k,s). For each nominal starting residue solve the resulting exact affine lower bounds and round upward within that residue. Independent literal tests enumerate full offset windows and future stride phases on 1152 fixtures. Run python -m unittest -v. Synthetic planning mathematics; no actual ticket or choice execution.

Exact fixed-launch predecessor: https://github.com/mitty93-lang/TheRiversEra/tree/c975caca1566f202752af6ff3473623d3f1ace8d .
