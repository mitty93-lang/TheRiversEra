# OrbitTailMoment v0.1.0

Sharp maximum probability that a declared bounded shared transition parameter crosses a specified inclusive trigger threshold. The scalar P is in [0,1] and may have any probability law; only mean m and second raw moment v are fixed. An admissible trigger is 0<t<1, and the event is P≥t. This is an uncertainty calculation for the parameter, not expected first-shortfall probability. It can also describe a threshold on a stipulated positive affine transform of P. Nothing is inferred about unknown real transition statistics, hardware, or operations.

Proof: for any pointwise majorant g of the threshold indicator, E[g(P)] bounds the event. The following three disjoint regimes give a valid quadratic majorant and a feasible law supported only where equality holds, yielding the exact optimum.

1. If m≥t and v≤(1+t)m-t, g=1 works. For m<1, put mass (m-b)/(1-b) at 1 and the rest at b=(m-v)/(1-m)≥t. For m=1 the law is the unit atom at 1.
2. If m<t and v≤mt, put a=(mt-v)/(t-m). Then 0≤a≤m<t and g(x)=(x-a)²/(t-a)² is nonnegative below t and at least one above or at t. Put mass (m-a)/(t-a) at t and the rest at a.
3. Otherwise choose g(x)=x(1+t-x)/t. On [0,t) it is nonnegative; on [t,1], g(x)-1=(x-t)(1-x)/t≥0. The law on {0,t,1} puts (m-v)/(t(1-t)) at t, (v-tm)/(1-t) at 1, and the remaining mass at zero. The selected regime ensures all three are nonnegative, using v≥m² and v≤m.

Each witness has exactly the required mass and moments by substitution. Closed threshold atoms matter. The three synthetic examples have exact maxima 1/2, 3/4 and 1. For 180 exact moment/threshold fixtures an independent finite linear optimizer uses Gaussian elimination over vertices of each witness-inclusive grid; all finite optima and primal/dual checks agree. Finite checks corroborate the implementation; the pointwise majorants and attaining laws prove continuum sharpness. Five tests include invalid inputs and actual isolated CLI.

Context: D. Bertsimas and I. Popescu, [Optimal Inequalities in Probability Theory: A Convex Optimization Approach](https://doi.org/10.1137/S1052623401399903), 2005. The explicit proof here is self-contained and restricted to the declared two moments and inclusive bounded tail.

Run `python -B -I orbittailmoment.py EXAMPLE.json` and `python -B -m unittest -v` after extraction. Standard library only.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Original MIT release.
