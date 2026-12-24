# ATHOS RadixWork Classroom Workshop v0.2.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

An offline classroom workshop for understanding why the same fraction can terminate in one numeral base and repeat in another. Instructors create a lesson of fractions and bases, print a question-only handout, collect an answer map and generate exact worked feedback. The native RadixWork expansion engine determines the reference digits, while a separate positional-value calculation checks the full fraction and accepts mathematically equivalent alternate representations. A limited digit budget may leave a nonzero exact remainder; feedback separates a correct partial display from a complete exact answer. No network, account or personal record is needed.

## Setup and quickstart

Extract the ZIP. Use Python 3.11+ with standard-library modules, no additional packages. Use python3 or py -3 if the Python launcher differs. A writable local directory is necessary.

```
python --version
python workshop.py --help
python -B -m unittest discover -v
python workshop.py handout lesson.json handout.html
python workshop.py check lesson.json answers.json result
python workshop.py verify lesson.json answers.json result
```

Open handout.html or result/feedback.html in a local browser and print. Exact machine-readable results live in result/result.json. The handout shows the declared question, base and digit budget, not reference digits or answers. The teacher can prepare different JSON inputs and repeat check using a different output directory. All artifacts can be retained for offline review.

The bundled five-question sample adapts original authored 1/28 and additional basic arithmetic examples; answers are fictional, no student information. The first question asks for 1/28 in base 10; the original native exact expansion is 0.03(571428). The reference for -4/7 with two fractional digits is -0.57 with exact unshown tail -1/700. The example response for the hexadecimal 31/2 is F.7, which differs from correct F.8 by -1/16. The binary quarter response 0.010 is accepted as equivalent to 0.01, and 0.(3) is exact for 1/3. Stdout from check is:

```json
{"action":"check","counts":{"correct_display_with_unshown_tail":1,"different":1,"exact":3}}
```

These are per-question outcomes, not grades. Correct display with tail means the displayed digits match the budget, while the actual numerical difference remains nonzero.

## Architecture

```text
lesson.json -> workshop.py validation -> radixwork.expand()
      |                                   |
      v                                   v
handout.html                        native digits/status
                                             |
answers.json -> positional parser           |
      |                                      v
      +------> exact Fraction values <- reconstruct reference
                         |
                         v
                 per-question feedback
                    |             |
                 result.json  feedback.html
                    |             |
                    +--- verify --+
                        (byte replay)
```

- workshop.py: input contracts, exact positional decoding, answer equivalence, independent reconstruction of native result as integer/prefix/repeat/tail, printable handout and feedback, deterministic verification.
- radixwork.py: unchanged native engine with exact integer division and repeated-remainder detection.
- test_workshop.py and test_radixwork.py: full lifecycle and reference regression checks, with 285 additional reconstruction cases and 702 legacy reconstruction checks.
- package.py: fixed-manifest exclusive source ZIP reconstruction. Local lessons and reports not listed in the manifest are excluded.
- RadixWork-v0.1.0.zip: intact historical original source and rights.

The reference value in base b is the signed sum of integer part, finite prefix P/b^p, repeating digits R/[b^p(b^r-1)], and any unshown tail for a truncated expansion. Here P and R are integer values of digit strings, p and r their lengths. The tail, if present, is the residual numerator divided by the original denominator and b^p. The independent reconstruction is checked against the target fraction before displaying feedback.

## Command reference

Use `python workshop.py --help` or `python workshop.py COMMAND --help`.

| Invocation | Purpose |
| --- | --- |
| workshop.py handout LESSON OUTPUT.html | Write a question-only HTML file, exclusively |
| workshop.py check LESSON ANSWERS FOLDER | Compute complete worked answer feedback; create a new directory containing result.json and feedback.html |
| workshop.py verify LESSON ANSWERS FOLDER | Recompute from original source bytes and compare both artifacts |
| radixwork.py EXAMPLE.json | Original single-fraction CLI, bases 2–36, budget 0–4096; outputs native JSON |
| package.py OUTPUT.zip | Rebuild source archive from SHA256SUMS, exclusively |

Exit 0: operation completed even if answer differences exist. Exit 2: invocation error, malformed or incompatible input, existing destination, handled disk error, or verification mismatch. No additional options are required. For source verification use sha256sum -c SHA256SUMS, or portable Python:

```
python -c "import hashlib,pathlib; p=pathlib.Path; assert all(hashlib.sha256(p(n).read_bytes()).hexdigest()==h for h,n in (l.split('  ',1) for l in p('SHA256SUMS').read_text().splitlines())); print('manifest OK')"
```

## Input schema

Lesson JSON requires exactly one root field cases, array of 1–40 unique objects. Each has exactly:

- id: 1–48 ASCII letters, digits, underscore or hyphen, starting alphanumeric.
- fraction: signed quoted integer or integer ratio, numerator at most five digits, denominator one to four digits, positive, with no leading zero except numerator zero. Decimal input is not accepted; use a ratio.
- base: integer 2–16.
- max_digits: integer 0–128 fractional digits.

Minimal lesson, save as mini.json:

```json
{"cases":[{"id":"third","fraction":"1/3","base":10,"max_digits":8}]}
```

Answers must be an exact object mapping each ID once to one notation string up to 180 characters. Save as mini-answers.json:

```json
{"third":"0.(3)"}
```

Run python workshop.py handout mini.json mini.html; python workshop.py check mini.json mini-answers.json mini-result; python workshop.py verify mini.json mini-answers.json mini-result. Expected: one exact answer.

Answer notation accepts an optional leading minus, integer digits (0–9 or uppercase A–F as permitted by base), optional decimal point with finite fractional digits and optional parenthesized nonempty repeating digits after that point. At least one integer digit is required. Whitespace, invalid base digits, exponent notation, ratios, plus sign and lowercase digits in an answer are rejected. A terminating representation with unnecessary zero digits and equivalent repeating notation are accepted by value. Truncated reference display has no ellipsis; enter visible digits only for partial-display feedback. The digit budget governs the native reference display, not the permissible length of an exact answer. Duplicate JSON keys are rejected; each JSON file limited to 100,000 bytes.

## Output schema and reading the results

Result root: schema (athos.radixwork.lesson.v1), lesson_sha256 and answers_sha256 (exact input-byte hashes), cases (array in lesson order), feedback (array in same order). Each case contains id, request (original four fields), reference with native original result (fraction, base, sign, integer, status, prefix, repeat, digits_generated, tail_remainder, tail_denominator), display (string), integer_value, prefix_value, repeat_value, unshown_tail, reconstructed (exact rational strings). Each feedback row contains id, answer, answer_value, target_value, difference (signed exact answer minus target), status.

Actual feedback for the budget-limited -4/7 example:

```json
{"id":"budget-seven","answer":"-0.57","answer_value":"-57/100","target_value":"-4/7","difference":"1/700","status":"correct_display_with_unshown_tail"}
```

The status exact means equality as rational numbers; correct_display_with_unshown_tail means expected native partial notation with nonzero unshown remainder; different means unequal to target and not that exact partial display. Invalid notation rejects the check before creating the output directory. The separate native status is terminating, repeating or truncated. The HTML gives the same reference decomposition and exact difference as readable worked feedback. Static HTML has no external dependencies or scripts. Graphical browser rendering not separately qualified.

## Workflow choices, limits and troubleshooting

Use Workshop for a series of classroom questions and worked answers; use native radixwork.py for a direct single fraction requiring bases above 16 or a larger expansion budget. This workshop covers ordinary exact arithmetic and positional notation, not encryption, codebreaking, numerical floating-point approximation or real-world signal processing.

When an output already exists, select a new path; no silent overwrite is allowed. If a write fails partway, inspect the created directory and rerun using a fresh destination. If verify reports a mismatch, independently compare source and answers against the saved receipt. An identical value with different input whitespace yields a different source hash by design. If notation is rejected, check uppercase digits and the declared base; every digit must be valid in that base. When a lesson uses a limited budget, a truncated display is only the visible prefix, not equality. Budget zero may yield only integer text. Worksheet JSON must match exactly and contain no unanswered cases; check your answer IDs before retrying. For repeated attempts use separate output folders; keep both if you wish to compare learning progress.

## Local data, backup and compatibility

No database, external access, accounts, or automatic collection. Source input and answer contents are copied or reflected in feedback; avoid learner names and other private information. Keep the lesson, answers, result directory and source ZIP together under local private file permissions. Backups use ordinary local file copies: close the command, copy all inputs and output folder to another private location, then run verify there using the copied input paths. The source manifest is for distributed code, not live learner data. Verification detects mismatch with recomputed data; it is not a digital signature or authorization mechanism. The original v0.1.0 interface stays intact. New result schema v1 has no automatic migration guarantee.

## Verification, provenance and licensing

Ten tests pass: six original and four new tests. New tests cover actual handout/check/verify, exact equivalent notation, alternate bases, 285 reconstructed reference fractions, invalid input, exclusive outputs and tamper rejection. Original tests include 702 independent arithmetic reconstructions. See FULL-PRODUCT-TESTS.txt and PROVENANCE.md. Package deterministic using python package.py ../rebuilt.zip.

Original MIT grant retained unchanged for historical material in LICENSE, NOTICE-LEGACY and RadixWork-v0.1.0.zip. New material uses LicenseRef-NULLIFY-Attribution-1.0 in LICENSE-SYNTHICSOFT-ATTRIBUTION, canonical URL https://github.com/mitty93-lang/NULLIFY/blob/15fde816d4314370b74ec3b3bab9c890cae1742f/LICENSE-SYNTHICSOFT-ATTRIBUTION. Preserve notices and author attribution. Contributions should add reproducible classroom inputs and reference arithmetic, not private learner records.
