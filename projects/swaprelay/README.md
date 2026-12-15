# SwapRelay

Compare a simulated two-link entanglement-swapping attempt with a direct-pair baseline. The workflow combines independently specified Bell noise for each link, classical readout errors, and herald probabilities. It reports success probability, conditional downstream teleportation fidelity, and success times ideal Bell weight separately. Conditional quality can improve while successful usable pair yield falls.

Inputs use Bell labels in I/X/Z/Y order. Heralds are probabilities for first pair, second pair, middle measurement, direct pair, respectively. A successful swap requires both pair heralds in the same trial and successful middle measurement. This excludes quantum memory or retries, equal-distance attenuation assumptions, dependence between heralds and errors, and hardware. For the run model the residual Bell label is the XOR of both resource labels and readout error. An independently programmed four-qubit amplitude projection checks every pure joint branch and middle outcome, rather than relying on that composition identity.

`python -I -B swaprelay.py EXAMPLE.json` compares one explicit illustrative near-term scenario. Invalid distributions exit 2 and a zero herald withholds conditional fidelity.

Programme baseline: StateRelay and BellSignal.
Foundational entanglement-swapping experiment: https://doi.org/10.1103/PhysRevLett.80.3891

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
