# OrbitTieDirectedSwitchPrice v0.1.0

The earlier CyclicChangeBudget counted each change equally. This model instead charges an explicit directional preparation fee, including the last-to-first change. It finds one campaign that minimizes the worst average total of monitoring and preparation across two fixed worlds. Preparation fees are common across scenarios.

Fix the first schedule and carry the last schedule, two cumulative reading bills, and preparation spent. Prefixes sharing these values have the same future options; retain one witness. At completion add the actual directed closing fee and compare the two world totals. The dynamic program is finite, not a polynomial bound in price bit lengths. Input costs are synthetic and one unknown world governs the full cycle.

For bill vectors (5,9), (8,6) over three runs, without preparation fees the optimum is 7. With fees 1 and 3 for opposite directions, a mixed campaign costs at least 7 + 4/3 and the best single-schedule campaign becomes optimal at 8. Run python -B -m unittest -v test_switch_price.py to compare all 50 profiles against explicit sequence enumeration. MIT. Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
