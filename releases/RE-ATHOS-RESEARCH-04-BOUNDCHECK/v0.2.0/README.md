# ATHOS BoundCheck Interval Workshop v0.2.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

A local educational mathematics workshop for exploring exact interval arithmetic, repeated-variable dependency, and the difference between conservative enclosures and finite observed samples. Specify arithmetic expressions over abstract decimal intervals. The preserved native BoundCheck engine propagates conservative rational intervals through named steps. The Workshop additionally partitions each input interval at its midpoint, constructs a conservative union of the resulting sub-box enclosures, and independently evaluates exact endpoint/midpoint assignments. It reports dependency overlaps, enclosure widths, reduction, sampled ranges and explicit sampled witnesses.

This is a mathematical exercise over abstract numbers, not measurement calibration, instrument certification, uncertainty quantification, physical system design or control. It does not infer statistics, distributions, engineering limits, or exact continuous extrema from sampled points. It is distinct from earlier geometry, numerical quadrature, regression, covariance and ordinal comparison tools.

## Installation and complete workflow

Python 3.10+ with the standard library. Extract the ZIP to a writable local directory. No additional libraries, credentials, server or external service needed. Substitute python3 or py -3 if your OS uses another launcher.

```
python --version
python workshop.py --help
python -B -m unittest discover -v
python workshop.py study lesson.json results
python workshop.py verify lesson.json results
```

Open results/report.html directly in a browser or print it. It displays each step's original enclosure, midpoint-partition enclosure union, finite sample range, exact width reduction and shared input dependencies. The accompanying JSON includes all exact rational values, native result, sample count and explicit witnessed assignments. CSV provides a flat summary per step. Replay recomputes all three saved files and compares their exact bytes; use a fresh destination when changing the lesson.

The bundled author-owned original multiplication example yields [741/100,861/100] and its divided result [741/200,861/200]. Two additional abstract examples show why interval dependency matters:

- For x in [1,2], x-x gives the original native interval [-1,1]. Midpoint-partition union tightens it to [-1/2,1/2]; sampled assignments all give exactly [0,0]. The original and refined enclosures remain conservative.
- For x in [-2,2], x*x gives the native enclosure [-4,4] because repeated operands are considered independently. Splitting at zero yields the enclosure [0,4]. Finite sampled values also span [0,4]. The exact mathematical nonnegative square range is explained by the sign split, not inferred from finite samples alone.

The three studies have 8 total sub-boxes and 15 sampled assignments. The source-byte hash is included in the stdout receipt and study JSON. No physical units or statistical measurements are assumed.

## Architecture and mathematical method

```text
lesson.json: bounded abstract intervals and named arithmetic steps
                    |
                    v
         workshop.py validation
                    |
                    +--> boundcheck.py native enclosure
                    |
                    +--> split each nonzero interval at midpoint
                    |       |
                    |       +--> exact native evaluation of every sub-box
                    |            union lower/upper across all sub-boxes
                    |
                    +--> independent scalar arithmetic at lo/mid/hi grid
                    |       find finite extrema and witnesses
                    |
                    +--> dependency sets, enclosure consistency, widths
                    |
                    v
           study.json / ranges.csv / report.html
                    |
                    v
          verify: replay and exact byte comparison
```

- Original boundcheck.py propagates intervals exactly through addition, subtraction, multiplication and division. Multiplication considers all corner products; division rejects denominator intervals containing zero.
- Workshop first requires a valid complete original enclosure. For each nondegenerate input [a,b], it uses two closed subintervals [a,(a+b)/2], [(a+b)/2,b]. Degenerate inputs retain one interval. The Cartesian product of these subintervals covers the entire original input domain. It evaluates the unchanged native interval engine on each box and takes min/max of all returned bounds. This union enclosure remains conservative; it may be narrower, not necessarily exact. Closed sub-box overlap at the midpoint does not invalidate the coverage.
- Independently, scalar arithmetic evaluates each combination of distinct values from {a,(a+b)/2,b}. Repeated references use the same input assignment. The sample range is only the min/max of those finite evaluated values; witness maps contain one input assignment attaining each. No extrapolation is performed.
- For each step, the input dependency set is the union of its operands' original-variable sets. Their intersection is reported as shared_input_dependencies; shared inputs suggest possible dependency inflation but do not prove any particular width loss.
- The code checks every partition enclosure is within its original native interval, and checks all sampled values lie within refined enclosure. Exact arithmetic uses Python Fraction. Decimal midpoint formatting is checked for exact reconstruction and original native validation before evaluation; only drawing coordinates are float.
- width_reduction = original width minus refined union width, exact nonnegative fraction.

## CLI details

| Command | Purpose |
| --- | --- |
| python workshop.py study LESSON.json FOLDER | Exclusive-create output folder and three artifacts |
| python workshop.py verify LESSON.json FOLDER | Reproduce from exact lesson and compare bytes |
| python workshop.py --help | List commands |
| python workshop.py study --help | Positional help |
| python workshop.py verify --help | Positional help |
| python boundcheck.py EXAMPLE.json | Original native single-recipe interval result |
| python package.py NEW.zip | Rebuild exact source ZIP from validated source manifest |

Exit 0 means study or replay passed. Exit 2 indicates invalid input, arguments, rejected divide/precision guard, existing output, handled file error or verifier mismatch. A whole invalid lesson is rejected before output generation; no incomplete result is presented. A divide rejected by original native interval analysis remains rejected; subdivision is not used to bypass the original zero-denominator hold.

## Exact input schema

UTF-8 JSON, maximum 65,536 bytes. Root is object with only cases (array of 1–6 entries). Each entry has exactly:

- id: 1–48 ASCII lowercase letters, digits, underscore or hyphen, starting lowercase letter; unique in lesson.
- recipe: object with exactly inputs and steps.
- inputs: 1–6 named intervals; name begins ASCII letter, followed by up to 39 ASCII letters, digits or underscores. Each value array exactly two endpoint strings, ordered lower then upper. Optional minus, 1–6 digits, optional decimal point with 1–6 fractional digits. No rational slash notation, exponent, JSON numbers or NaN. Equal endpoints allowed.
- steps: 1–16 objects, fields exactly name, op, left, right; all strings. Name follows the native input name syntax and is distinct from all earlier names. op must be add, subtract, multiply, divide. left/right refer to earlier inputs or named steps. Forward references, divide-by-zero-containing intervals and malformed names rejected. Native 256-bit numerator/denominator intermediate bound also applies to finite point evaluation.

Duplicate JSON keys are rejected. The maximum midpoint partition count is 64 per case and finite sample assignments 729, lower if input intervals are degenerate.

Minimal runnable lesson mini.json:

```json
{"cases":[{"id":"dependency","recipe":{"inputs":{"x":["1","2"]},"steps":[{"name":"difference","op":"subtract","left":"x","right":"x"}]}}]}
```

```
python workshop.py study mini.json mini-result
python workshop.py verify mini.json mini-result
```

Expected: two sub-boxes, three sample assignments, original [-1,1], refined [-1/2,1/2], sampled [0,0], shared input x, width reduction 1.

## Output schema and exact examples

study.json has schema (athos.boundcheck.workshop.v1), source_sha256 (hexadecimal exact input-byte hash) and cases (array in lesson order). Each case includes id, native (schema and steps exactly from boundcheck.evaluate), partition_count, sample_count, steps (ordered original expression steps). Every expanded step contains:

- name, operation: original step and operator.
- shared_input_dependencies: sorted original input IDs referenced by both operands.
- original: [lower,upper] conservative native enclosure.
- partition_union: [lower,upper] conservative refined enclosure.
- sample_range: [minimum,maximum] finite sampled observed values.
- width_reduction: original width minus partition width, exact fraction string.
- sample_lower_witness and sample_upper_witness: each map of all initial inputs to exact rational values.

Example actual dependency step:

```json
{"name":"difference","operation":"subtract","shared_input_dependencies":["x"],"original":["-1","1"],"partition_union":["-1/2","1/2"],"sample_range":["0","0"],"width_reduction":"1","sample_lower_witness":{"x":"1"},"sample_upper_witness":{"x":"1"}}
```

CSV header:

```csv
case,step,operation,shared_inputs,original_lower,original_upper,partition_lower,partition_upper,sample_lower,sample_upper,width_reduction,partitions,samples
```

partition and sample counts are case totals repeated for each expression step; do not sum them across rows. The static SVG bars use original enclosure for relative visual scale; exact values are in accompanying tables. Degenerate original ranges are plotted as a single point. Graphical browser rendering was not separately qualified.

## Interpretation, workflow choices and troubleshooting

Choose Workshop to compare dependence, interval partitioning and exact finite-grid samples. Choose original boundcheck.py for a single large recipe (native up to 32 inputs and 32 steps; original decimal limits differ), with no exhaustive grid or report output. Neither program infers probability, real measurement error, unit conversion, physical operation or control.

For a rejected lesson inspect decimal strings, endpoint order, step reference ordering, number of inputs/steps and allowed operations. If a denominator enclosure includes zero, the exercise is outside the native domain; use another mathematically valid recipe, rather than treating finite nonzero sampled values as a proof. If native intermediate precision guard trips, simplify the classroom expression and use a smaller exact numeral. If output exists choose a new folder. Interrupted writes may leave a partial folder; inspect it and generate a fresh one. If verify rejects a modified file, restore the exact source and original outputs or generate a separate fresh study. Source whitespace changes source hash even when math values are identical.

A large difference between enclosure and finite sample range is a teaching prompt, not a proof that the enclosure is wrong. Finite samples do not certify extremal values over the continuum. Partition union is conservative under the original input box and native arithmetic; repeated-variable correlation may still make it loose. The workflow intentionally performs one fixed midpoint split and does not search an optimum.

## Local data, backup and compatibility

No database, authentication, cloud process, external communication, equipment, or automatic data collection. Output contains abstract lesson-derived numbers and witness values; avoid private records. Copy lesson, result folder and exact source ZIP together to a private backup location and run verify against the copied lesson. SHA-256 reproducibility does not authenticate authors or evidence. The new study schema v1 differs from original single-recipe v0.1.0 input, which remains usable unchanged. Future schema migration is not guaranteed.

## Qualification, tests and rights

Ten tests pass: six original and four new. The new independent oracle checks 56 distinct signed interval/operation combinations (zero-denominator cases excluded for division), evaluating 81 rational assignments each, for 4,536 exact independent samples. It verifies original corners, refined containment and repeated-reference scalar cancellation. Other new checks cover fractional midpoint precision, malformed arithmetic and divide-zero hold, full fresh CLI study/replay and tamper/no-overwrite cases. Preserved original tests include exact decimal, conservative dependency, malformed inputs, precision guard and CLI.

```
sha256sum -c SHA256SUMS
python -B -m unittest discover -v
python package.py ../rebuilt.zip
```

Portable source manifest check:

```
python -c "import hashlib,pathlib; p=pathlib.Path; assert all(hashlib.sha256(p(n).read_bytes()).hexdigest()==h for h,n in (l.split('  ',1) for l in p('SHA256SUMS').read_text().splitlines())); print('manifest OK')"
```

The fixed manifest package excludes local generated outputs and caches. Original BoundCheck-v0.1.0 ZIP, native source, original sample/tests/expected and MIT grant/notice are preserved. New material uses LicenseRef-NULLIFY-Attribution-1.0 with canonical URL https://github.com/mitty93-lang/NULLIFY/blob/15fde816d4314370b74ec3b3bab9c890cae1742f/LICENSE-SYNTHICSOFT-ATTRIBUTION . Retain all original notices and creator attribution. Contributions should supply abstract classroom fixtures and independently reproducible exact arithmetic.
