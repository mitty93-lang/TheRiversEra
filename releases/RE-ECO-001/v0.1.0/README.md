# EcoCount v0.1.0

EcoCount compares biodiversity counts from existing samples. It reports how many taxa were seen, how many equally common taxa would represent the same diversity, and how many taxa a fixed-size draw would be expected to find. This helps field classes and analysts see when observed richness and dominance tell different stories.

The worksheet describes the supplied counts only. It does not extrapolate to unseen taxa, infer that one site is ecologically healthier, or correct mismatched field methods. Choose comparable collection methods and taxonomic resolution before interpreting differences.

## Run

Python 3.10+; no dependencies or network. CSV columns are `sample,taxon,count`. Each sample–taxon pair is unique. Zero rows are accepted but do not increase observed richness. Specify a common sampling depth no larger than the smallest sample, or leave it blank to use that depth automatically. One run accepts up to sixteen depths.

```sh
python ecocount.py example.csv --depth 2 4
python -m unittest -v
python package.py /tmp/EcoCount.zip
```

Order 0 is observed richness, order 1 is exponentiated Shannon entropy, and order 2 is the inverse Simpson concentration, all expressed as effective taxa. Rarefied richness is the sum of the inclusion probabilities in a draw without replacement. Drawing two observations from the balanced 2/2 example yields 1.6666666667 expected taxa; from the 3/1 case it yields 1.5, though both cases have two observed taxa. The examples are constructed observation tables for instruction.

## Evidence

- [Hill (1973), diversity and evenness](https://doi.org/10.2307/1934352): unifies observed number, Shannon and Simpson measures.
- [Jost (2006), entropy and diversity](https://doi.org/10.1111/j.2006.0030-1299.14714.x): interpretation as numbers equivalent to equally common taxa.
- [Hurlbert (1971), expected taxa](https://doi.org/10.2307/1934145): hypergeometric expectation conditional on a finite collection. [NOAA technical documentation](https://noaa-edab.github.io/tech-doc/exp_n.html) provides a survey application.
- Independent tests enumerate every small-sample subset for five count profiles and use a separate exact binomial-coefficient oracle. No simulation or random draws are needed to calculate the result.

MIT source allows readers to audit the abundance and depth rules.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
