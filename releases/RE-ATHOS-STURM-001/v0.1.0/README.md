# RootWitness v0.1.0

Count how many distinct real zeros a polynomial has inside a rational interval, without sampling or floating-point guesses. The output includes the signs and degrees of the Sturm sequence, so the variation difference can be inspected. Repeated roots count once.

Run `python3 -I -B rootwitness.py EXAMPLE.json` with an ascending coefficient array (degree up to 16) and a strictly ordered interval. Use exact integers or quoted rational numbers. A zero polynomial or an interval endpoint that is itself a root is rejected with exit 2 and no JSON. The tool counts roots; it does not locate or approximate them.

[Michel Coste, An Introduction to Semialgebraic Geometry](https://perso.univ-rennes1.fr/michel.coste/polyens/SAG.pdf#page=6) describes Sturm's exact sign-variation rule. The authored cubic x(x−1)(x+1) has three distinct roots between −3/2 and 3/2. Independently generated factorizations check 200 exact counts including multiplicities; the true count comes from the distinct in-range factors, not the Sturm computation.

ATHOS public mathematical research, 2026-12-15 10:10:07 UTC. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
