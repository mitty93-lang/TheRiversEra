# YieldParity

YieldMoment limits a first-round acceptance tail when only one- and two-trial observations are known. YieldParity takes the mathematical limit: suppose every proper subset of n trials is independent with the same marginal p, but joint independence for all n is not established. Even this does not certify every finite yield target.

Subtract the product law from any joint law with those proper marginals. Summing the difference over the value of any one bit gives zero with all other bits held fixed. The difference therefore changes sign across every cube edge and must equal t times (-1)^number-of-successes throughout the cube. Nonnegative probabilities give exact bounds on t; evaluating the two endpoint laws gives the sharp tail interval and explicit count distributions. The product law is t=0. For four fair trials and a target of two, the allowable tails are 1/2 to 7/8, whereas the independent value is 11/16.

This is offline mathematical research for understanding the assumptions in simulated Bell purification yield. No device data, hardware or live network operation. Run `python -I -B yieldparity.py EXAMPLE.json`. The independent suite reconstructs the full joint distribution from each witness and checks proper subset marginal probabilities and observed tail.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
