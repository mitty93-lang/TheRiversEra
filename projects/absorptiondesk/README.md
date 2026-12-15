# AbsorptionDesk v0.1.0

See how a finite transition model ends. AbsorptionDesk reports the probability of each terminal outcome, expected number of transitions, and variance from every starting state. It is an offline check for classroom models and deterministic review of already specified probability tables.

Run `python3 -I -B absorptiondesk.py WALK.json`. JSON input contains ordered unique state labels and a square transition matrix (up to 30 states); rows must sum to one exactly. Probabilities are integers or quoted fractions/decimals. A terminal outcome has an exact probability-one self-transition. If any state cannot reach an outcome, or the input is malformed, the program exits 2 and emits no JSON. Results describe the supplied model; this tool does not estimate transition probabilities or issue forecasts.

## Mathematical reference and independent checks

[Grinstead and Snell, Introduction to Probability, chapter 11](https://www.stat.yale.edu/~jtc5/251/readings/ProbabilityBook_GrinsteadSnell.pdf#page=423) gives the fundamental matrix and worked nearest-neighbor walk (examples 11.13–11.14). The five reference states here are neutrally named and the numeric 1/2 transitions transcribed. If Q is the transient block and R reaches outcomes, the tool solves (I−Q)t=1 for expected time and (I−Q)B=R for the absorption probabilities. Expanding (1+remaining time)^2 gives the second-moment system (I−Q)s=2t−1; variance is s−t². Exact rational elimination solves each system. Every state must reach a terminal outcome in the positive-probability graph, which is sufficient in a finite fixed chain for eventual absorption with probability one.

The textbook walk has transient means 3, 4 and 3 steps; right-end probabilities 1/4, 1/2 and 3/4. The independently derived quadratic mean and quartic variance controls use a symmetric integer walk with endpoints 0,N: mean t=i(N−i), variance t(N²−2−2t)/3 and right-end probability i/N. The closed forms satisfy the one-step boundary recurrences. Tests check 136 positions, three results each (408 comparisons), plus 12 independent geometric waiting cases. The five-state variances are 8, 8 and 8 steps squared.

ATHOS public mathematical research, 2026-12-15 00:40:07 UTC cycle. No ATHOS runtime or operational artifacts are included.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT; see LICENSE and NOTICE.
