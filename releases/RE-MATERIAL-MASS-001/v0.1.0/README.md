# FormulaLedger v0.1.0

FormulaLedger helps materials students and laboratory data stewards reproduce a formula weight and see which atomic-weight assumptions affect it. It parses ordinary material formulas, parentheses and hydrate separators, then reports exact decimal endpoint calculations and per-element contributions from a saved reference table.

```sh
python -B formulaledger.py weight-facts.csv CaCO3 SiO2 'CaSO4·2H2O' 'Ca(OH)2'
python -B -m unittest -v
```

Python 3.10+, standard library. Supply one or more formulas and a local table. The bundled 17-element reference covers common minerals and materials; unsupported elements fail explicitly. A hydrate separator can be a centered dot or ASCII dot. The endpoints use published NIST intervals where present and the published central value where a single weight is given. The reported range is therefore the result of those chosen inputs, not a confidence interval or a sample-specific assay. Point-value source annotations are retained for traceability but their uncertainty is not propagated. No isotopic labeling, reaction prediction, preparation or handling instructions.

**Reference check.** Calcite produces 100.08469–100.08891 g/mol and quartz 60.08206–60.08554 g/mol. The separately published NIST Chemistry WebBook formula weights, 100.087 and 60.0843 respectively, fall inside these output intervals. Tests also verify arithmetic independently, plus hydrate and parser edge cases. The reference values use the publisher's WebBook calculation conventions and are a separate presentation, not new laboratory measurements.

[Primary NIST atomic-weight source](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ascii=ascii2) · [Calcite](https://webbook.nist.gov/cgi/cbook.cgi?ID=B6004659) · [Quartz](https://webbook.nist.gov/cgi/cbook.cgi?ID=C14808607). The release includes a factual projection, not the HTML pages. `SOURCE-BENCHMARK.json` gives exact downloaded page hashes and sizes. To reproduce the table, save the atomic-weight page locally, run `python -B project_nist.py original.html`, and compare the result with `weight-facts.csv`. NIST is credited for the factual references and evidence.

Software created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
