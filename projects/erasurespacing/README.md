# ErasureSpacing

Plan the timing of a fixed number of attempts to deliver the two classical correction bits in simulated quantum-state teleportation. Both bits arrive unmodified or the packet is erased, and an erased transmission is known. Integer ticks share a stationary two-state Markov channel; this is a simulation, not hardware or a network benchmark.

For stationary erasure probability p and nonnegative correlation r, transition erased-to-erased after d ticks is f(d)=p+(1-p)r^d. Sampling at gaps d_i therefore gives total failure p times the product of f(d_i). Fix a deadline H and n attempts. Monotonicity lets an optimal policy use the full span when n>1. For interior p,r, log f has second derivative p(1-p)(log r)^2 r^d/f(d)^2 >= 0. Replacing gaps a,b with a+1,b-1 when b-a>=2 cannot raise the sum of log f. Repeating this proves balanced integer gaps are optimal. At p or r equal to 0 or 1 the factors are constant across positive gaps or failure is zero, so the returned schedule still works. With one attempt the failure is p. With r=1, stationarity means the starting distribution is specified, not that the chain mixes.

The sender uses the first successful correction; if all copies fail the receiver substitutes a maximally mixed state. The reported average fidelity is (1-E)(1+2b)/3+E/2, with failure probability E and independently specified identity probability b for a Bell-diagonal resource. Spacing minimizes erasure. It maximizes this average only when b>=1/4; the tool always optimizes delivery probability. Correction flips, correlated Bell noise, decoding delays and variable costs are excluded.

Run `python -I -B erasurespacing.py EXAMPLE.json`; impossible schedules exit 2 without a result. Independent enumeration takes powers of the full transition matrix rather than evaluating its reduced scalar formula.

Primary protocol: https://doi.org/10.1103/PhysRevLett.70.1895

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
