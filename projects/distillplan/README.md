# DistillPlan

One offline study for choosing a simulated Bell purification plan that meets both conditional identity quality and actual finite-batch availability. DistillAxis studied basis trajectories against expected yield; PairBudget sized a fixed purification sequence. DistillPlan enumerates basis choices and early stopping, computes exact finite trial count probabilities, and produces the smallest sufficient raw pair budget for the joint requirement. It reports chosen depth, basis indices, conditional identity and probability of meeting the output count under its model.

The process starts with identical independent Bell-diagonal resource pairs, discards odd leftovers each round, and uses ideal local operations and independent postselection. It enumerates up to three rounds, all cyclic basis schedules, and counts up to 64 raw pairs. Increasing supply cannot lower the chance for any fixed sequence and terminal identity is independent of the finite retained count under the model, so the minimum input for each qualifying sequence is found by exact search. Tie-breaks prefer fewer rounds, higher success probability, then earliest basis sequence. This is simulated design, not a device or network qualification.

Run `python -I -B distillplan.py EXAMPLE.json`. Invalid horizon exits 2. Separate tests enumerate raw counts, basis sequences and actual binary branches with an independently derived recurrence.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
