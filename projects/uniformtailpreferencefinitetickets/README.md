# UniformTailPreferenceFiniteTickets v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

An exact quote policy may call for probabilities a deployment cannot express with a small, fixed number of equally likely choices. This release asks what guarantee survives when the planner has N abstract tickets and must put an integer number on each quote before learning the exchange rate. It does not create tickets, dispatch choices or pay any bill.

For the previous three-quote fixture at zero excess tolerance, three distinct quote regions must be covered. Four tickets can allocate 2, 1, and 1, so the best worst-rate probability is 1/4 rather than continuous 1/3. Six tickets allow 2, 2, and 2 and recover 1/3. Two tickets cannot cover all three regions and yield zero at some rate. If the promised confidence is 30 percent, four tickets force tolerance one in this fixture, whereas six tickets meet the promise with tolerance zero.

For any tolerance, the earlier greedy interval certificate gives k covering quotes and k witness rates such that each quote covers at most one witness. With N tickets, some witness receives at most floor(N/k) tickets, since the witness masses are disjoint. Balanced counts over the k covering quotes make every rate receive at least floor(N/k). Dividing by N gives the exact achievable probability. To invert the guarantee, e = ceil(N times requested confidence) tickets must qualify at every rate. Equivalently, the continuous cover size must be at most floor(N/e). The previous inverse tolerance solver finds the smallest feasible tolerance for that cap.

An independent oracle enumerates all weak integer compositions of the tickets among quotes, values every literal quote/tolerance crossing and intervening interval, and uses the exact e-th ranked excess to verify inverse tolerances. Two archived tests cover 108 independent combinations. Run `python -m unittest -v` or `python tail_preference_finite_tickets.py`. MIT. [Exact continuous inverse predecessor](https://github.com/mitty93-lang/TheRiversEra/tree/a7928f00356192a81ed813b355737fc6b848679a/releases/RE-ATHOS-UNIFORMTAILPREFERENCEQUOTETOLERANCE-001/v0.1.0).

[Download immutable ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/a6675dba6d4298df4789f407090d79e838287a9f/releases/RE-ATHOS-UNIFORMTAILPREFERENCEFINITETICKETS-001/UniformTailPreferenceFiniteTickets-v0.1.0.zip).
