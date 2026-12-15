# ResistorBin v0.1.0

Find the best resistor combination you can make from the parts already in your bench drawer. ResistorBin compares available single parts and two-part series or parallel combinations. It ranks by worst-case deviation at the stated tolerances, so a nominal match does not hide its potentially wider range.

Run `python3 -I -B resistorbin.py STOCK.json`. The JSON inventory supplies the target resistance in ohms, the allowed error percentage, and up to 128 identified stock lots with nominal ohms, tolerance percentage, and quantity. Use numeric integers or quoted exact decimals and fractions. Zero-count lots and combinations that need more than the stock count are skipped. The report preserves exact numbers. The CLI exits 0 if at least one combination meets the budget, 1 with a usable report if none qualifies, and 2 without JSON for invalid input.

This application compares resistance only for passive educational bench work. It does not select power ratings, temperature coefficients, component voltage limits, or circuits for mains or safety-critical use.

## Reference and verification

The example uses values that appear in the [Vishay Dale Decade Table](https://www.vishay.com/docs/31001/dectable.pdf). Lot quantities and 1% tolerances are example inputs, not observed parts or tolerances inferred from the series. Series and parallel laws follow [OpenStax University Physics, section 10.2](https://openstax.org/books/university-physics-volume-2/pages/10-2-resistors-in-series-and-parallel). Both equivalent-resistance functions are increasing in each positive component, so exact worst-case endpoints occur when all selected resistors are at their respective lower or upper limits.

The hand control uses 3,300 Ω and 6,800 Ω in series. At ±1% each: nominal 10,100 Ω, minimum 9,999 Ω, maximum 10,201 Ω, and worst error 2.01% from 10,000 Ω. It is the only match of 16 candidates with a 2.2% budget. The four-corner independent oracle computes both topologies for 36 component/tolerance combinations (72 equivalent-range comparisons), including unequal tolerances and exact budget boundaries.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT; see LICENSE and NOTICE.
