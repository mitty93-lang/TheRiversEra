# UniformTailContributors v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC · MIT.

UniformExcess returns overall excess after a threshold. This independent follow-on computes the conditional mean of every component among strict exceedances, useful for explaining which synthetic energy contributions are high in an overloaded cohort. This is conditional accounting, not causal attribution or a measured independence claim.

Reflect each independent uniform component as Y_i=b_i-X_i. The exceedance region maps to a clipped nonnegative simplex. For each set of crossed upper faces, translate the affected coordinates and apply inclusion-exclusion. A positive simplex intercept q has volume q^n/n!, and its unnormalized first moment in any coordinate is q^(n+1)/(n+1)! by integrating parallel sections. For a translated coordinate, add its shift times simplex volume. Divide each alternating first moment by the box volume and exceedance probability, then reflect back. All arithmetic exact, at most twelve supports. A zero-probability condition has no conditional mean.

With three independent unit-uniform components and threshold 2, probability is 1/6 and each conditional mean is 3/4. Conditional sum 9/4 agrees with threshold plus expected excess among exceedances. Independent two-variable oracle integrates the conditional mass and first moment using exact quadratic quadrature on actual kink intervals; 1,275 paired cases, with translated supports. Isolated packaged CLI test included. Synthetic civilian analysis only. No hardware or operations claims.
