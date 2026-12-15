# SampleRisk v0.1.0

Plan the fewest held-out observations needed to certify predeclared error limits when classes have unequal allowed rates and failure counts. This is an exact mathematical companion to SwitchHoldout: the latter evaluates given data, while SampleRisk computes a fixed design before seeing outcomes. It does not collect signals or certify equipment or people.

    python -I -B samplerisk.py EXAMPLE.json

Supply overall confidence and groups [maximum_error_rate, admissible_error_count, maximum_samples]. Probabilities are quoted rational strings. The solver returns a minimum total, achieving allocation and per-group error budgets, and the best certificate one sample short. If no plan fits the caps, it shows the best attainable maximum-size certificate. Invalid constraints exit 2. The plan passes only when every observed count is at or below its predeclared acceptance count.

For group g, at n samples and permitted failures k, the maximum probability of accepting a group with true error rate at least p is the binomial lower tail at p, by stochastic monotonicity. Sum these probabilities to bound the probability of any false certification, without requiring independence across groups. Independence and identical sampling within each group and preregistered fixed sample counts remain assumptions. For each possible total sample count, additive costs compose by min-plus convolution: retaining only the least summed tail per prefix and total is optimal because every future cost depends only on its own allocation. The first total with cost no greater than 1−confidence is optimal for this union-bound design class. The bound is conservative and is not a posterior probability or a power guarantee.

The tests enumerate all allocations in 80 seeded small designs via independently recursive binomial probabilities and check the exact one-class zero-error boundary. Primary source: [Clopper and Pearson](https://doi.org/10.1093/biomet/26.4.404) for exact binomial inference. Inputs are original synthetic design assumptions; no human experiments or real measurements.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
