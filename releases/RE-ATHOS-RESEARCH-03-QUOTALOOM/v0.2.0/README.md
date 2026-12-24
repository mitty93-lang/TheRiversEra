# ATHOS QuotaLoom Classroom Lab v0.2.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

An offline mathematics lab for teaching proportional allocation of indivisible abstract tokens using exact fractional quotas. Students can vary the total by one, see every category's whole-unit allocation, examine exact rounding error, identify equal-remainder ties and count equally optimal boundary choices. The lab also detects counterintuitive transitions in which a category's allocation decreases even while the total increases. This is an arithmetic exercise, not a real-world allocation, procurement, electoral districting or workforce-planning system.

The lab is based on the original QuotaLoom from ATHOS public research tranche 03. It retains the original native engine while adding bounded multi-scenario studies, exact error verification, explicit tie analysis, consecutive-total comparisons, and persistent printable and machine-readable results.

## Setup and complete quickstart

Use Python 3.10 or later with the standard library. Extract the ZIP into a writable local folder. No packages, credentials, network service or cloud account are needed. Substitute python3 or py -3 depending on your OS.

```
python --version
python lab.py --help
python -B -m unittest discover -v
python lab.py study lesson.json results
python lab.py verify lesson.json results
```

Open results/report.html directly in a browser or print it. It highlights transitions with a decrease, shows each category's units, exact aggregate rounding error and number of equally optimal boundary tie choices. results/allocations.csv can be opened in a spreadsheet without a network connection. results/study.json retains every native row, full mathematical explanation, source hash and exact transitions.

The original authored sample divides 29 abstract tokens according to weights 5, 3 and 2, obtaining 14, 9 and 6. The second authored example studies weights 5, 3 and 1. At total 4, token counts are (2,1,1); at total 5, they are (3,2,0), so the third category loses one and the other two gain one. This is a known consequence of largest-remainder mathematics. The equal-weight example demonstrates alphabetical tie breaking even when several alternatives have exactly the same absolute rounding error.

The quickstart output has action study, scenarios 3, decrease_transitions 1 and a SHA-256 of the exact lesson bytes. Running verify prints the same counts with action verify. It recomputes the entire study and matches all three saved files byte-for-byte. Modify the lesson JSON for another scenario and use a new output folder.

## Architecture and data flow

```text
lesson.json (bounded abstract token scenarios)
              |
              v
lab.py validate IDs, weights and total range
              |
              +---> quota.py native exact apportionment per total
              |
              +---> independent exact remainder and error checks
              |     tie cutoff and alternative-count certificate
              |
              +---> consecutive-total conservation and decreases
              |
              v
stored study.json / allocations.csv / report.html
              |
              v
verify: recompute from lesson and match every output
```

The original quota.py uses integer division and exact fractions. For category weight w, total N and sum W, its quota is Nw/W. Each category first receives the floor; the remaining indivisible tokens are awarded in descending fractional remainder order, with alphabetical ID as the tie rule.

The lab computes each fractional remainder, identifies which categories strictly exceed the award cutoff, determines the tied candidates and how many of those receive the remainder award. With t tied candidates and k awards among them, there are binomial(t,k) tied optimal choices. The native selected choice remains deterministic; the lab does not silently change it. If no additional awards are needed, cutoff is null, there are no tied or mandatory awards, and the one floor-only choice is counted.

For the error check, the sum of absolute deviations |allocation - quota| is calculated using exact rational arithmetic and verified against the remainder formula: sum of fractional remainders + number of extras - 2 × sum of awarded remainders. Among floor/ceiling allocations, awarding the largest fractions minimizes this objective. Independent tests enumerate all feasible integer compositions within the bounded reference grid and confirm both minimum error and number of tied minima. The consecutive-total delta is checked to sum to one, even if one or more categories individually lose a token.

## Commands

| Command | Purpose |
| --- | --- |
| python lab.py study LESSON.json FOLDER | Exclusive-create a new study folder and three reproducible exports |
| python lab.py verify LESSON.json FOLDER | Recompute expected artifacts and compare bytes |
| python lab.py --help | Show commands |
| python lab.py study --help | Show positional arguments |
| python lab.py verify --help | Show positional arguments |
| python quota.py EXAMPLE.json | Original single-total apportionment CLI |
| python package.py NEW.zip | Rebuild reviewed source archive from SHA256SUMS |

Exit 0 means operation succeeded, including a valid study with a decrease transition. Exit 2 is invalid arguments/data, file access failure, existing output folder or mismatching verifier output. No options are required apart from standard argparse help. If the original native CLI is used, it retains its original input contract and limits.

## Exact input format

UTF-8 JSON, maximum 64 KiB. Root must be an object with only scenarios, an array of one to eight distinct scenario objects. Each contains exactly:

- id: ASCII lowercase letter followed by up to 47 lowercase letters, digits, underscore or hyphen.
- weights: one to 16 unique IDs, each starting lowercase letter and up to 64 lowercase alphanumeric/underscore/hyphen characters. Weights are integers 0 to 1000, with at least one positive weight.
- start: integer first total, 0 to 300.
- stop: integer last total inclusive, 0 to 300 and not below start. The difference stop-start cannot exceed 100.

No JSON Boolean or floating-point substitute for an integer. Duplicate fields are rejected.

Minimal runnable lesson mini.json:

```json
{"scenarios":[{"id":"basic","weights":{"a":1,"b":1,"c":1},"start":2,"stop":3}]}
```

```
python lab.py study mini.json mini-result
python lab.py verify mini.json mini-result
```

At total 2: each exact quota is 2/3, a and b each receive one, c receives zero. Absolute error is 4/3. All three IDs are tied at cutoff 2/3, choose two, optimal tie choices 3. At total 3, each gets one with zero error. The transition delta is {a:0,b:0,c:1}.

## Result schema

Root JSON includes schema (athos.quotaloom.lab.v1), source_sha256 of lesson file bytes, and scenarios (array in input order). Each element contains scenario (original input), totals (array of inclusive ascending totals), transitions (one entry per adjacent pair) and decrease_transition_count.

Each total object includes native (full preserved original result: schema, units, total_weight, tie_rule, remainder_award_order and rows comprising id, weight, quota_exact, floor, extra and units), remainders (category-to-exact rational string map), absolute_error (exact rational string), cutoff (rational string or null), mandatory_awards (IDs above cutoff), cutoff_tied_ids (ordered IDs at cutoff), awards_among_tied (integer count), optimal_tie_choices (integer binomial count). No floating-point arithmetic is used in quota calculations.

Transition objects have from, to, delta (each ID's new units minus previous units), decreases (IDs with negative change). Actual demo fragment:

```json
{"from":4,"to":5,"delta":{"alpha":1,"beta":1,"gamma":-1},"decreases":["gamma"]}
```

CSV columns:

```csv
scenario,total,category,weight,exact_quota,floor,extra,units,previous_total_change,absolute_error,optimal_tie_choices
```

Each row is one category and total; absolute_error and optimal_tie_choices are whole-total metrics repeated across category rows, not per-category values and should not be summed. First rowset's previous_total_change is blank. Negative change means the category receives fewer tokens after increasing the total. The report is static HTML without scripts or external assets, highlights decreases and includes the exact input digest. Actual graphical browser rendering was not separately qualified.

## Choosing a workflow, troubleshooting and limitations

Use the Lab to teach a range of adjacent totals and compare different mathematical scenarios. Use original quota.py for one apportionment with its larger original bounds (up to 10,000 categories and trillion-scale integer values). Lab does not optimize actual resources, allow statutory constraints, guarantee monotonicity, or adjudicate fairness. Do not interpret its mathematical allocation as a real-world decision. The number of tied choices counts choices at the largest-remainder cutoff under exact absolute-error optimality, not all possible allocations or policy options.

A rejected file may have missing/extra fields, noninteger values, duplicate IDs, all-zero weights, a backwards range or exceeding the bounded study. Start from the included lesson. If output exists, pick a new folder; the tool never overwrites. If interrupted writing, inspect the partial folder and use a fresh path. Verify requires the byte-identical lesson and saved outputs; any modified CSV, JSON or HTML fails. Whitespace changes to an input JSON may preserve the mathematical result but change source SHA. When explaining ties, use a stable naming policy: alphabetical IDs intentionally break equal fractional parts, and renaming may change which tied categories receive extras. Changing total by one can produce a net increase of one with several simultaneous losses/gains.

## Local storage and privacy

No database, automatic collection, user account, or transmission. Study outputs reflect input category IDs and weights; keep fictional identifiers and do not store sensitive personal records. Copy original lesson, outputs and exact version ZIP to a separate local backup directory. Verify the copied study with the copied lesson. This is a reproducibility check, not a signature or identity proof. The v0.2.0 study schema is distinct from original v0.1.0 single-scenario native input; the original command remains unchanged. No automatic migration of future schema versions is promised.

## Qualification and provenance

Twelve tests pass in a clean extraction: eight original native tests and four lab tests. The new exact oracle independently enumerates all integer compositions for weights 0–3 in three categories except all zero and totals 0–8 (567 configurations), confirming the objective and number of equally optimal allocations. Other tests cover zero total, exact cutoff ties, invalid Boolean/bounds, CLI study/replay and altered CSV rejection. Original tests separately cover exact original sample, native ties and large integer cases, known decrease example and independent oracle. Verify source checksum manifest:

```
sha256sum -c SHA256SUMS
python -B -m unittest discover -v
python package.py ../rebuilt.zip
```

Portable Python checksum verification when sha256sum is unavailable:

```
python -c "import hashlib,pathlib; p=pathlib.Path; assert all(hashlib.sha256(p(n).read_bytes()).hexdigest()==h for h,n in (l.split('  ',1) for l in p('SHA256SUMS').read_text().splitlines())); print('manifest OK')"
```

The fixed manifest package builder excludes local study folders and caches. Historical original v0.1.0 source, sample, expected results, tests and MIT license are included byte-exact, including the original nested ZIP. New material uses LicenseRef-NULLIFY-Attribution-1.0; keep attribution and original notices intact. See PROVENANCE.md. Canonical grant: https://github.com/mitty93-lang/NULLIFY/blob/15fde816d4314370b74ec3b3bab9c890cae1742f/LICENSE-SYNTHICSOFT-ATTRIBUTION . Contributions should contain reproducible abstract classroom scenarios and exact reference comparisons, not real resource data.
