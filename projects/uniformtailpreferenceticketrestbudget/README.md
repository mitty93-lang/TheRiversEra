# UniformTailPreferenceTicketRestBudget v0.1.0

A planner can fund safeguards between three exceptional additions, but the total available required regular volume is fixed. For three needs, ordinary additions of +3 or +6, and rare additions of +1, the best 30% starting count from floor six is 18 with no safeguard, 15 with budgets one through three, and 12 with budget four. At budget four, assigning all four units between the first and second exceptional additions is uniquely optimal. Dividing them evenly cannot reproduce the benefit. This compares scheduling requirements, not money or actual draws.

Enumerate exact nonnegative integer compositions across meaningful inter-exception intervals; the final exception has no subsequent interval. First reachable residues for each composition determine the earliest start. The output reports each exact budget separately and all tied plans, so taking the best row up to any capacity gives an at-most-budget answer. Enumeration is intended for small numbers of intervals and budgets; no runtime claim beyond the finite model.

Run `python -m unittest -v` for 36 independent literal scenario menus across 450 complete placement plans, then `python tail_preference_ticket_rest_budget.py` to see the worked frontier. Prior RestPlacement 4eddc07b4cf482a65616d7aba9101595602e2558. Adam Joseph Rivers, CEO and Founder, Synthicsoft Labs LLC. MIT.
