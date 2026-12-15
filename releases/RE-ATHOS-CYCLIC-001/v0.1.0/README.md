# CyclicReserve v0.1.0

An ideal lower-bound test for periodic energy storage: find the smallest reservoir that can repeat a supplied net-energy cycle forever and recover an exact dispatch proving it. Use this reference to check more detailed orbital feasibility models before introducing losses, power limits or hardware behavior.

    python -I -B cyclicreserve.py EXAMPLE.json

Python 3.10+; input JSON has net_wh (1–512 ordered signed energy values). Use integer Wh or quoted decimals of at most three decimal places. Output is exact integer milliwatt-hours (mWh). Positive values are net generation, negative values are net deficit. The original fixture has zero net energy and requires exactly 250 mWh because two deficits meet across the cycle boundary. Negative total is a valid infeasible result. Excess precision, including decimal JSON floating-point values, is rejected with exit 2 and no partial JSON; the program never rounds.

## Why the bound is exact

Let d_i be the signed interval energies and S their cycle sum. No dispatch can repeat if S < 0, since curtailment only removes energy. For S ≥ 0, let r_i be the maximum of zero and the negated net energy over every forward window starting at boundary i of at most one cycle. Any repeating dispatch needs at least r_i at that boundary: storage cannot supply the worst window from less, and curtailment cannot help. Windows longer than a cycle cannot increase the deficit, since removing a complete cycle subtracts nonnegative S from their energy sum.

Conversely, set boundary storage equal to r_i and curtail r_i + d_i − r_(i+1) during interval i, with indices taken modulo the cycle. The curtailment is nonnegative: any window contributing to r_(i+1) is either shorter than a full cycle (prepend d_i and use the definition of r_i), or a full cycle whose deficit is nonpositive. The boundary equations hold by construction, with equal initial/final storage and total curtailment S. This realizes capacity max(r_i), so the largest circular deficit is both necessary and sufficient. Curtailment is an ideal bookkeeping disposal of interval energy; states are at interval boundaries, with no sub-interval, efficiency, power, temperature or equipment guarantees.

[USACE EM 1110-2-1420, Chapter 12](https://www.publications.usace.army.mil/Portals/76/Users/182/86/2486/EM_1110-2-1420.pdf#page=139) describes the related sequent-peak reservoir deficit method. This release independently constructs the explicit periodic witness. Unlike OrbitReserve, capacity is unknown and terminal storage must equal initial storage; unlike OrbitLoadCeiling and OrbitWitness, it does not search for allowable constant load from a fixed start. Tests independently enumerate reachable states for all small schedules without using cumulative deficits.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
