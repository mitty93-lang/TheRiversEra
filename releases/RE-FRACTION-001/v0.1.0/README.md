# FractionBasis v0.1.0

Convert the proportions in an existing composition table between mass fraction and amount fraction (mole fraction). The worksheet explains why equal numbers of entities need not mean equal masses. It keeps the input basis explicit and returns exact fractions. It does not model any reaction, material behavior, or procedure for mixing substances.

    python fractionbasis.py --basis amount A:2:10 B:1:40
    python -m unittest -v

For each component supply a label, a nonnegative observed amount, and a positive molar mass in grams per mole. Use grams with the mass basis or moles with the amount basis. The example uses abstract components: A is two-thirds of the amount and one-third of the mass. Mean molar mass is 20 g/mol.

The [IUPAC amount-fraction definition](https://goldbook.iupac.org/terms/view/A00296) and [mass-fraction definition](https://goldbook.iupac.org/terms/view/M03722) specify the distinct ratios. Tests directly construct 256 exact count/mass combinations. The example identifies no physical substances. Requires Python 3.10+, with no network or dependencies.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
