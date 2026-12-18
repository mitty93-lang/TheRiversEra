# OrbitTieJointPriceRegret v0.1.0

A plan with the smallest worst bill can still feel expensive in a cheap scenario. OrbitTieJointPriceProfiles optimized the largest bill across joint price profiles. Here we compare that with minimax regret: for each price world, subtract the best bill a planner could attain if that world were known in advance. The operating schedule is still selected once using the same legal cuts and template count in all worlds. The scenario optima are benchmarks, not operating forecasts.

First solve each individual scenario to get its perfect-information bill. The robust peak of a candidate band is its largest price sum. The robust regret of a band is the largest difference between its scenario price sum and the associated perfect-information bill. Since maximum over bands and scenarios commutes with subtracting a constant per scenario, the full schedule's regret is the maximum of its band regrets. Opening the phase circle at each possible legal cut reduces the calculation to an exact bottleneck path with a fixed number of bands. To break ties, first optimize the primary objective, then constrain every band to its optimal threshold and optimize the secondary objective. This avoids incorrectly using a local lexicographic rule inside a bottleneck recursion.

In the archived three-world example the perfect-information floors are 13, 15 and 21. With exactly two templates, minimizing worst bill yields bill 21 and regret 3. Minimizing regret yields regret 1 and bill 22. The two approaches optimize different guarantees on the same underlying price support. This is a finite synthetic nested outage model, not a recommendation to ignore absolute affordability or evidence about actual tariffs.

Independent checks enumerate all permitted circular cut sets, replay bills for every physical outage start, and verify both objectives and the chosen schedules across 63 price menus.

```sh
python -I -B joint_regret.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
