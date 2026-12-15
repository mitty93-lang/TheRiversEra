# BellRepeat v0.1.0

BellRepeat tests whether repeating the two classical correction bits improves a simulated teleportation protocol when errors persist across retransmissions. It reports the number of classical bits sent, the exact distribution of decoded joint errors, and the resulting average and worst-state fidelities. Both estimates use the same initial error distribution and independent Bell resource; one uses your transition matrix, the other assumes independent repeats.

## Run

```sh
python -I -B bellrepeat.py EXAMPLE.json
python -I -B bellrepeat.py INVALID.json
python -B -m unittest -v
```

The malformed even repeat count exits 2 without a result. The input contains an ordered Bell distribution and an initial classical error distribution, both in I/X/Z/Y order (no bit, low bit, high bit, both); four ordered transition rows give the next error conditional on the current error. All distributions sum exactly to one. Repeat counts are distinct odd integers from 1 through 15.

The solver counts both flipped-bit totals jointly while tracking the last error. It applies coordinatewise majority decoding, then passes the resulting distribution to unchanged BellSignal channel composition. The fresh-error comparison redraws the initial distribution independently at every attempt. The initial distribution need not be stationary, so outside cases where it is stationary the comparison also changes later marginal probabilities. Both curves exclude erasure, time-varying channel transitions, decoding delay, retry signaling and hardware. The result concerns simulated quantum-state transfer, not matter transport.

## Reproduced result

The supplied case uses 80% persistence and a 20% fresh draw at each transition, so every send has exactly the same marginal errors. Sending three copies uses six classical bits and brings exact average fidelity to 53102233/58593750 (about 0.9063), versus 2237233/2343750 (about 0.9546) under independence. One copy gives 3391/3750 (about 0.9043); the gain is therefore about 0.0020 in the persistent case rather than 0.0503. If every error persists, no odd repeat count helps. No physical measurement or causal network model is claimed.

Independent verification enumerates complete error paths instead of aggregating them and compares against binomial majority formulas and perfectly persistent limiting cases.

Primary protocol: [Bennett et al., Physical Review Letters 70, 1895 (1993)](https://doi.org/10.1103/PhysRevLett.70.1895).

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
