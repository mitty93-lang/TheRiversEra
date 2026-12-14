# MonoFit v0.1.0

MonoFit fits an ordered sequence that must stay level or move in one direction. It chooses the increasing or decreasing sequence closest to the input by weighted squared error, and shows exactly which adjacent points were combined. It verifies the resulting fit against an exact optimality certificate.

Use it to teach monotone regression or compare completed measurements where there is an independently justified ordering constraint. Row order is meaningful and no points are reordered. This worksheet does not infer a direction, extrapolate between or beyond points, assign statistical significance, or change the input data.

## Run

Python 3.10+; no dependencies or network. Input CSV columns are `point,observed,weight`, in meaningful order. Weights must be positive decimals. Use weight 1 for equal weighting. Specify `--direction down` for a nonincreasing fit; default `up` means nondecreasing.

```sh
python monofit.py example.csv
python monofit.py example.csv --direction down
python -m unittest -v
python package.py /tmp/MonoFit.zip
```

The illustration pools 10 (weight 1) and 8 (weight 3) to 8.5, and 11 and 10 at equal weights to 10.5. The weighted squared discrepancy is 3.50. The pool-adjacent-violators stack merges adjacent blocks whenever their means violate the desired ordering, and also merges equal means. Means and comparisons use exact rational arithmetic; decimal output is for display.

## Evidence

- [Ayer et al., 1955](https://doi.org/10.1214/aoms/1177728423) gives the historical adjacent-pooling construction.
- [Best and Chakravarti, 1990](https://doi.org/10.1007/BF01580873) treats the method as a dual feasible active-set algorithm for isotonic regression.
- Independent exhaustive partition enumeration checks the best fit for 81 profiles in both directions. Positive weight scaling, reversal, deliberate certificate perturbations, rational nontermination and a 5000-point pool are separate checks.
- The certificate verifies nonnegative oriented weighted residual prefixes, zero final residual sum, and zero residual prefix at every strict jump. Together with a feasible sequence and positive weights, these conditions establish optimality for the stated least-squares objective.

MIT source and tests make the calculation reproducible and inspectable.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
