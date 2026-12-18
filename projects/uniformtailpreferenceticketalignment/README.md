# UniformTailPreferenceTicketAlignment v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

What is the earliest safe starting budget if later budgets grow only in fixed batches? With three required quote choices and a lower bound of 14 tickets, start at 15 and add batches of three to meet the exact one-third target forever. Batches of two cannot meet that same target for every future size. At 30%, a three-ticket stride can start at 15, whereas a one-ticket stride must start at 18.

Confidence is 1/k - r/(kN) for budget N and remainder r modulo k. For target g below 1/k, each reachable residue imposes N >= r/(1-kg) on its first visit. For each of the k possible starting residues, align the lower starting bound to that residue and raise it by multiples of k until all first-cycle inequalities hold. Pick the earliest aligned start. If g equals 1/k, all visited remainders must be zero, so stride and start must both be multiples of k. A higher target is unreachable. Independent literal tests examine 2640 cases. Run python -m unittest -v. Synthetic mathematics only.

Stride predecessor: https://github.com/mitty93-lang/TheRiversEra/tree/d8444294596be1c4e9b6e4706152db4922aad75d .
