# ReserveEnvelope v0.1.0

Find the smallest ideal storage reservoir that can accommodate every periodic energy trace in a bounded uncertainty family. This proof builds on CyclicReserve and complements ChargeFront, whose input trace is fixed. It tests a civil offline energy budget and does not design or control hardware.

    python -I -B reserveenvelope.py EXAMPLE.json

Input steps are [nominal_net_Wh, maximum_adverse_variation_Wh]. Bound each interval's adverse fraction between 0 and 1, and bound the sum of those fractions by budget. The output gives the least feasible capacity with a binding adverse schedule and circular interval; if one possible cycle has negative total energy, no finite reservoir works. Rational strings preserve exact values. Negative uncertainty magnitudes exit 2. This is a worst-case set, not a probability model. Each scenario repeats with its own periodic dispatch; the result does not certify a common causal dispatch for unknown disturbances between cycles.

For a fixed repeatable lossless schedule with curtailment, CyclicReserve proves that capacity equals the largest nonnegative circular cumulative deficit. Maximizing over uncertainty commutes with maximizing over the finite set of windows. In a given window, allocate the budget first to the largest shortfall weights in that window; if a smaller weight received budget while a larger weight remains partly unused, transferring the budget cannot reduce the deficit. Thus sorting plus one possible fractional allocation gives an attaining witness. First run the same maximization on the whole cycle to check energy balance. The algorithm omits rate constraints, efficiency losses, degradation and nonlinear loads.

The sample needs 7 Wh with a budget of 1.5 adverse steps, from the wrapped final/first window. An independent brute-force reachability implementation compares 144 seeded small profiles, enumerating half-unit allocations and integer states after scaling units by two. [USACE EM 1110-2-1420, Chapter 12](https://www.publications.usace.army.mil/Portals/76/Users/182/86/2486/EM_1110-2-1420.pdf#page=139) discusses the related fixed-series sequent-peak method.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
