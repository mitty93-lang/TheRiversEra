# SwapWindow

An exact renewal model showing when a short-lived quantum memory improves the simulated heralded pair rate without dropping conditional state-transfer fidelity below a specified target. It extends SwapRelay’s same-tick policy. This is a mathematical model of two independent links, with no control hardware, signed network actions, or physical performance claims.

A trial begins with one generation tick for both links. Simultaneous successes go straight to a swap. If exactly one succeeds, retain it for up to k additional ticks while attempting only the missing link. A success consumes that attempt tick and ends the trial; a timeout or neither first-tick success also resets it. Swap is instantaneous and succeeds independently with probability s. A stored ideal pair aged j ticks has Bell identity probability (1+3r^j)/4; the newly generated pair is ideal.

For one-link success probability w and missing-link probability q, the j-th retry is reached with probability w(1-q)^(j-1). Summing these terms gives extra tick expectation; multiplying by q gives swap-attempt probability, and multiplying by the Bell weight gives fidelity numerator. Renewal reward gives successful swaps per tick as success probability divided by mean trial length, not a mean of ratios. Fidelity conditions on successful swaps; absent any successes it is undefined. The sweep checks every integer budget and picks the highest rate satisfying the fidelity target, breaking ties toward less waiting.

Run `python -I -B swapwindow.py EXAMPLE.json`. Negative wait budgets exit 2. Independent verification traverses the full finite tree rather than using the summed expressions, including always-failing and perfectly retaining boundaries.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
