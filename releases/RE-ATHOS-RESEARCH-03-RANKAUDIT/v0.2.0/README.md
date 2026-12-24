# ATHOS RankAudit Concordance Workshop v0.2.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

A local statistics workshop for comparing the ordering of paired abstract observations. It combines the preserved native exact Spearman rank calculation with independent average-rank verification, individual rank differences, Kendall tau-b, exhaustive pairwise concordance/discordance and tie classifications. A complete study saves reproducible JSON, two CSV views and a printable static rank-line report. Designed for learning descriptive ordinal mathematics on fictional numerical observations; do not use it for evaluating people, hiring, grading individuals or consequential assessments.

The original RankAudit belongs to ATHOS public research tranche 03. This workshop expands its exact paired-score comparison into a multi-case learning workflow, not a regression fit, covariance propagation or probabilistic forecast.

## Install and quickstart

Python 3.10 or newer, standard library only. Extract the ZIP to a writable private folder. No server, additional libraries, internet access, account or administrator privileges are required. On Windows use py -3 when python is unavailable; Unix may use python3.

```
python --version
python workshop.py --help
python -B -m unittest discover -v
python workshop.py study lesson.json results
python workshop.py verify lesson.json results
```

Open results/report.html locally in a browser and print if desired. The rank-line graphic joins each observation's first and second midrank. Exact tables below it show all observation ranks and differences. The two CSV files permit inspecting individual ranks and every pair relation, but do not include the original input values. JSON contains the full structured result, input SHA-256, mathematical terms and both measures. Graphical rendering itself was not separately qualified.

The original authored five-pair sample has four concordant pairs, four discordant pairs, one tie only on the first axis and one tie only on the second axis. Spearman rho squared is 25/1444, signed rho approximately -0.1315789473684210526315789; Kendall tau-b is exactly zero. The reverse-order four-point example has six discordant pairs and both measures -1. The final constant-first-axis example produces explicit undefined measures while retaining mathematically valid rank and pair tables.

The CLI prints:

```json
{"action":"study","cases":3,"source_sha256":"93005acfbb7437af7d64a471bef5b38f3e435788b3050221e41ca39f898cc4a4","undefined":1}
```

Verification reports the same counts and digest with action verify, after byte-matching all four artifacts. For another study, supply a new lesson and a new directory.

## Architecture and mathematical logic

```text
lesson.json (paired abstract decimal observations)
           |
           v
workshop.py: validate cases and pair identity by row
           |
           +--> rankaudit.py original Spearman and midranks
           |        |
           |        v
           +--> direct rank arithmetic certificate
           |
           +--> each unordered pair -> direction/tie classification
           |        |
           |        v
           +--> exact Kendall numerator and denominator-squared
           |
           v
study.json / ranks.csv / pairs.csv / report.html
           |
           v
verify: replay from exact lesson and match every artifact
```

The native rankaudit.ranks orders values ascending, beginning at rank 1; equal values receive the mean of their occupied ranks. It returns integer doubled ranks to avoid rounding. Workshop independently verifies each doubled rank by counting the number of observations strictly below it and equal to it. Native Spearman is Pearson correlation of these average ranks. Its squared coefficient is returned as an exact rational string along with signed decimal coefficient and integer dot/norm terms.

For each pair of distinct observation rows i<j, Workshop compares the direction of the change between the two axes:

- concordant: both nonzero directions agree.
- discordant: directions oppose.
- first_only_tie: the first axis is tied, the second is not.
- second_only_tie: the second axis is tied, the first is not.
- both_tied: both directions are zero.

These mutually exclusive categories sum to n(n-1)/2. Kendall tau-b is (C-D)/sqrt((C+D+T)(C+D+U)), with C/D concordant/discordant counts and T/U first-only/second-only ties respectively. Both-tied pairs contribute neither to numerator nor denominator. The signed decimal approximation uses precision 25; the squared coefficient and integer terms are exact. If either axis is constant, both measures are undefined: the Studio reports null coefficient fields and retains the valid pair/rank data. No false correlation value is substituted.

Spearman compares distances between rank positions; Kendall compares pairwise ordering, adjusted for ties. Their numerical values can differ even on the same observations. Neither indicates causation, confidence intervals, significance, predictive accuracy or measurement quality.

## CLI reference

| Command | Function |
| --- | --- |
| python workshop.py study LESSON.json FOLDER | Exclusive-create a new folder and four result artifacts |
| python workshop.py verify LESSON.json FOLDER | Reproduce and compare exact artifact bytes |
| python workshop.py --help | List commands |
| python workshop.py study --help | Positional argument help |
| python workshop.py verify --help | Positional argument help |
| python rankaudit.py EXAMPLE.json | Original native one-case Spearman CLI |
| python package.py NEW.zip | Fixed source-manifest deterministic rebuild |

Exit 0: study/verify succeeded, including cases with explicitly undefined correlations. Exit 2: invalid input, command, file access, existing output folder, or verification mismatch. The preserved native CLI by itself returns exit 2 for an undefined constant ranking; Workshop deliberately retains it as an educational case. Original native input supports up to 10,000 pairs, but the Workshop bounds the explicit quadratic pair table to 40 observations per case.

## JSON input contract

UTF-8 JSON up to 65,536 bytes; root object requires exactly cases (an array of 1–8 unique case objects). Each case requires exactly:

- id: 1–48 ASCII lowercase alphanumeric/underscore/hyphen characters, first a lowercase letter.
- pairs: 2–40 arrays of exactly two ordered decimal strings. The first and second numbers are paired observed values at the same row. Each string is optional minus followed by 1–16 digits and optional decimal point plus 1–12 fractional digits. No exponent, NaN, slash fraction, whitespace or JSON number literal. Duplicate object keys rejected.

Case rows need not be sorted. Identical values and identical pairs are allowed. No text names, identifiers other than abstract case names, or private human records. A rank table reflects ordering and equality even though raw input values are not copied.

Minimal runnable lesson:

```json
{"cases":[{"id":"basic","pairs":[["1","3"],["2","2"],["3","1"]]}]}
```

Save as mini.json. Run python workshop.py study mini.json mini-result, then python workshop.py verify mini.json mini-result. Each of the three unordered pairs is discordant; Spearman and Kendall are -1, exact squared values 1, and first rank sequence 1,2,3 compared with second 3,2,1.

## Exact result schema and interpretation

study.json root fields: schema (athos.rank-audit.workshop.v1), source_sha256 (64-character exact lesson-byte hash) and cases (array in input order). Each case contains:

- id: original case name.
- observations: one-based row, rank_first, rank_second, rank_difference (second minus first; exact rational strings).
- ties: first and second objects each listing groups and observations participating in tied groups.
- pair_counts: five nonnegative classification counts, one for each relation above.
- pair_relations: first_row, second_row (one-based indices in increasing order), relation (classification name), for every unordered pair.
- spearman: status (defined or undefined_constant_ranking); native (full original result with schema, pair count, ties, doubled_rank_dot, doubled_rank_norms_squared, spearman_rho and rho_squared_exact), null when undefined.
- kendall: status, tau_b_decimal, tau_squared_exact, numerator, denominator_squared. Undefined correlation has null decimal/squared fields.

Example from the original tied sample, actual Kendall object:

```json
{"denominator_squared":81,"numerator":0,"status":"defined","tau_b_decimal":"0","tau_squared_exact":"0"}
```

The first CSV header is case,row,first_midrank,second_midrank,second_minus_first. The second is case,first_row,second_row,relation. All pair rows are unordered combinations represented once in increasing row-index order; the ordering does not refer to the observed values. Fractions such as 5/2 are exact rank positions, not approximate decimals. HTML uses static SVG (rounded drawing coordinates only) and exact tables, with no script execution or external resources.

## Workflow choices, boundaries and troubleshooting

Use Workshop when you need multiple cases, exact individual rank/tie explanations, both measures and portable reproducibility. Use native rankaudit.py alone for a single Spearman comparison over larger inputs without the quadratic pair table. This tool is for abstract paired numerical learning, not evaluating individuals, grading students, screening applicants, judging performance, or establishing scientific claims.

If input is rejected, check the exact root/case fields, case ID syntax, decimal-string format and maximum rows. If an axis is entirely tied, undefined is mathematically correct; inspect the pair table rather than assigning a zero. When an output folder exists, choose another. If an interruption leaves a partial folder, retain it for inspection and generate a new one. Verify rejects any changed artifact or different source hash; do not manually edit reports to force a match. Input whitespace can change the source digest while leaving arithmetic unchanged. Compare paired observations by their original row order; reordering one axis independently changes the underlying pairing. A common permutation of both axes preserves aggregate coefficients but changes row-based exports.

## Local privacy, backup and compatibility

The app retains only input digest, rank order, row positions and relation summaries in exports, not the original numeric data. However, ranks may reveal relationships or ordering, and source hashes are not anonymization. Use fictional classroom input and avoid personal or confidential data. Keep original lesson, four outputs and exact source ZIP under local private permissions; back up by ordinary local file copies and verify the copied artifact folder against the copied lesson. No database, credentials, telemetry, networking, external publishing or automatic deletion. Replay is not an authentication or signing scheme. The new v1 study schema differs from the unchanged historical v0.1.0 single-case input; future migration support is not assumed.

## Tests, provenance and rights

Ten native and workshop tests pass. The four new tests include end-to-end CLI, output tamper rejection, bounds and constant-axis handling. The exhaustive independent oracle evaluates all 6,561 pairs of length-four sequences over values 0,1,2 and checks both exact Spearman squared and Kendall squared/denominator plus every pair classification. The six unchanged historical tests include 120 untied permutations of five values, a tied reference, monotone examples, maximum original sample length and native CLI.

Verify and rebuild:

```
sha256sum -c SHA256SUMS
python -B -m unittest discover -v
python package.py ../rebuilt.zip
```

Portable Python checksum alternative:

```
python -c "import hashlib,pathlib; p=pathlib.Path; assert all(hashlib.sha256(p(n).read_bytes()).hexdigest()==h for h,n in (l.split('  ',1) for l in p('SHA256SUMS').read_text().splitlines())); print('manifest OK')"
```

See PROVENANCE.md for exact original release and attribution. Historical RankAudit-v0.1.0.zip, source, sample, tests, MIT grant and notice are preserved. New first-party material uses LicenseRef-NULLIFY-Attribution-1.0; canonical URL https://github.com/mitty93-lang/NULLIFY/blob/15fde816d4314370b74ec3b3bab9c890cae1742f/LICENSE-SYNTHICSOFT-ATTRIBUTION . Preserve all original notices and creator attribution. Contributions should use abstract paired numbers and independently reproducible arithmetic.
