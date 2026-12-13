# AgeBasis v0.1.0

AgeBasis converts laboratory-reported normalized fraction-modern values to conventional radiocarbon years. It keeps reported assay limits separate from finite age estimates, and shows why a symmetric error band on a fraction becomes an asymmetric band after logarithmic conversion.

Useful for archaeology and geoscience coursework, reviewing lab exports, and checking calculation pipelines. It takes already corrected fractions as input. It does not measure samples, normalize raw counts, model the atmosphere, correct reservoir effects, or produce calendar dates. Conventional BP uses AD 1950 as a reporting reference.

## Run

Use Python 3.10+, with no dependencies or network calls. Supply CSV columns `sample,kind,fraction_modern,sigma_fm`. Enter fractions, not percentages: 50% becomes `0.5`. Set `kind` to `estimate` for a positive measured fraction with nonnegative one-standard-deviation input. A lab's declared positive upper assay limit uses `upper_limit`, with blank `sigma_fm`. The tool does not infer a detection limit.

```sh
python agebasis.py example.csv
python -m unittest -v
python package.py /tmp/AgeBasis.zip
```

The conventional transform is −8033 × ln(fraction modern). For estimates, the worksheet reports the transformed center, the first-order scale 8033 × σ/f, and both transformed endpoints of the supplied one-sigma input band. A nonpositive lower fraction makes the old end open. A reported upper fraction limit maps to a lower age bound. Limits and endpoints round outward at 0.001 year; the displayed digits are calculation precision, not added instrument precision. Negative conventional values for fractions above the modern reference do not determine sample collection dates.

## Provenance and validation

- [Stuiver and Polach, Reporting of ¹⁴C Data](https://doi.org/10.1017/S0033822200003672) establishes the conventional half-life of 5,568 years and the reference basis.
- [Woods Hole Oceanographic Institution, NOSAMS calculations](https://www2.whoi.edu/site/nosams/radiocarbon-data-and-calculations/) gives the formula for an already-corrected fraction modern.
- [Radiocarbon journal author instructions](https://www.cambridge.org/core/journals/radiocarbon/information/author-instructions/preparing-your-materials) distinguish conventional BP and calendar-calibrated results.
- Tests check half and quarter modern fractions (rounding to 5,568 and 11,136 BP), use independent quadrature and finite differences, and distinguish a reported limit from a finite estimate. Example inputs are explicit instructional cases, not physical samples.

The MIT source is available for reproducing, auditing and adapting the conversion.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
