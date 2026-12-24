# GridSurvey Lab v0.2.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — The Rivers Era, ATHOS educational research tranche 02.

A local classroom laboratory for graph-coordinate measurement practice, with teacher-authored exercises, printable polygon handouts, pseudonymous learner submissions, exact native geometry feedback, persistent attempt history and cohort review exports. No sign-in, service, network or learner tracking. All student identifiers are fictional/local aliases; keep the SQLite database private.

## Quickstart: complete two-attempt lesson

Python 3.10+, standard library. Extract the source ZIP. In the extracted directory run:

```
python lab.py class.sqlite init
python lab.py class.sqlite exercise lesson1 lesson.json
python lab.py class.sqlite handout lesson1 handout.html
python lab.py class.sqlite submit lesson1 learnerA attempt-one.json
python lab.py class.sqlite feedback lesson1 learnerA feedback-one.html 1
python lab.py class.sqlite submit lesson1 learnerA attempt-two.json
python lab.py class.sqlite feedback lesson1 learnerA feedback-two.html 2
python lab.py class.sqlite cohort lesson1 class-progress.csv
```

Open the local handout HTML in a browser and print if desired. It shows labeled schematic outlines and blank working space without giving answer areas. Coordinates, not printed physical measurements, define the exercise. The teacher gives students the scale and coordinate diagrams; each answer file maps outline IDs to recorded areas. The bundled exercise reuses the original authored graph-paper samples; the two authored answer files illustrate a discrepancy and its correction. They do not contain real learner records.

The original triangle reference is 3/4 square cm. The first submission records 81/100, which is outside the stated 1/20 tolerance. The second corrects to 3/4, so neither outline is flagged. Each attempt and its native feedback is permanently retained in the local class database; new commands restart cleanly. Cohort CSV shows aliases, attempt number, outline count and flagged-check count, not assumed grades or inferred ability. The teacher remains responsible for feedback and instruction. A native grid audit not applicable to a shape is a flag, not an automatic student failure.

## Inputs and outputs

Teacher exercise JSON: unit, unit_per_grid_step, allowed_area_error, outlines. Each outline includes a short ID, vertices and integer_grid_audit Boolean, but omits recorded_area. Add one to 20 outlines, with labeled coordinates bounded to ±100 for diagrams. Use bounded decimal strings (not JSON numbers or slash fractions) according to the original native geometry contract. IDs and learner aliases are restricted to simple alphanumeric, underscore and hyphen names; use no identifying student information. A submission supplies exactly the declared IDs. Input is limited to 1 MB. Invalid submissions produce no attempt. Exercise IDs are immutable; create a new exercise for a changed lesson. Re-running a submission appends a new numbered attempt. Existing HTML and CSV outputs cannot be overwritten.

Each feedback report is a standalone static HTML file with exact recorded/reference area, signed difference, tolerance flags and scaled centroid for each outline. History is retained by alias and exercise; generated reports do not run scripts. The teacher can compare individual attempts in separate HTML files and review all attempts via CSV. The original GridSurvey CLI remains available: `python gridsurvey.py example.json`; exit 1 marks a valid report with review flags.

## Verification

Run `python -B -m unittest discover -v`, `sha256sum -c SHA256SUMS` and `python package.py ../rebuilt.zip`. Six original native geometry tests (including 49 independent rectangle references) plus the multi-process classroom workflow test validate handout generation, two learners, correction, exact feedback, invalid submission rejection, history persistence, export and no overwrite. HTML outputs generated as semantic static files; graphical rendering not separately qualified. The source-only tool is educational; no physical measurement certification, diagnostic or live equipment claims.

Original GridSurvey v0.1.0 source, tests, MIT notice and exact nested ZIP are preserved. New v0.2.0 material uses LicenseRef-NULLIFY-Attribution-1.0; see LICENSE-SYNTHICSOFT-ATTRIBUTION. The prior LICENSE applies to original material only.

## Architecture and data flow

```text
Teacher lesson.json ──> lab.py exercise ──> SQLite exercises
                                  │                  │
                         validate via survey()      │
                                                     ▼
                             handout.html <── lab.py handout
                                                     │
Learner answer JSON ──> lab.py submit <───────────────┘
                          │
                          ▼
                  gridsurvey.py survey()
                     │          │
               planar.py      lattice.py
               area and       convex lattice count
               centroid       + independent enumeration
                     └─────┬────┘
                           ▼
                  SQLite attempts (numbered)
                     │                    │
                     ▼                    ▼
              feedback HTML          cohort CSV
```

- `lab.py`: command parser, strict classroom JSON, exercise/attempt storage, static SVG handout, feedback and cohort export. Each command opens the database for one transaction and closes it.
- `gridsurvey.py`: unchanged native survey adapter. Computes scaled areas and compares recorded values against tolerance; calls the original exact geometry engines. In the optional integer-grid path its own independent half-plane enumeration checks lattice counts up to the configured work bound.
- `planar.py`: exact fraction arithmetic for simple polygon area and centroid; rejects degeneracy, overlapping edges, and self-intersection. `lattice.py`: strictly convex integer-lattice boundary/interior counts. No floating-point approximation is used for reference results; schematic drawing coordinates alone are rendered as floats.
- `package.py`: reconstructs the source ZIP from the reviewed SHA256SUMS, verifies each listed file and never discovers student records or local outputs.
- `test_lab.py`, `test_gridsurvey.py`: integration and preserved native regression tests. `EXPECTED.json` belongs to the legacy survey sample; `DEMO-RESULT-DIGESTS.txt` records classroom demonstration receipts.

The database has two tables: exercises(name primary key, spec canonical JSON); attempts(exercise foreign key, alias, attempt number, response canonical JSON, report canonical JSON; key exercise/alias/attempt). The submission transaction reserves the next attempt number and commits the answers and feedback together. An invalid submission never creates an attempt. Reports can be regenerated from stored results rather than recalculated, preserving the assessment history. There is no update/delete command for historical attempts.

## Installation and environment

Download and extract the release ZIP into a new directory. A writable local folder is required for the class database and HTML/CSV exports. Python 3.10 or newer with standard-library sqlite3 is the supported target; no pip installations, server, cloud account or network access are needed. Use `python3` on Unix or `py -3` on Windows instead of `python` if necessary.

Preflight:

```
python --version
python -c "import sqlite3, fractions, json; print(sqlite3.sqlite_version)"
python lab.py --help
python -B -m unittest discover -v
```

On systems without sha256sum, verify the source manifest with Python:

```
python -c "import hashlib,pathlib; p=pathlib.Path; assert all(hashlib.sha256(p(n).read_bytes()).hexdigest()==h for h,n in (l.split('  ',1) for l in p('SHA256SUMS').read_text().splitlines())); print('manifest OK')"
```

The original v0.1.0 command and JSON format remain unchanged. An original survey JSON includes recorded areas, so it is not directly an exercise input: remove each recorded_area field and put it into an answer map as the sample files demonstrate. The classroom database is introduced in v0.2.0, with no automatic migration or interchange promised with future versions. Keep the versioned ZIP alongside any backup.

## Command reference

Every command starts with `python lab.py DB` (DB is a SQLite path). Use `--help` after the program or after any subcommand for its full positional syntax.

| Subcommand and arguments | Function | Success stdout JSON |
| --- | --- | --- |
| `init` | Creates a new DB exclusively | created: true |
| `exercise NAME FILE` | Validates lesson JSON and creates immutable exercise | exercise: NAME |
| `handout NAME FILE` | Writes SVG-based HTML lesson without computed answers | exported: basename |
| `submit NAME ALIAS FILE` | Validates exact answer JSON; appends next numbered attempt | exercise, alias, attempt, report |
| `feedback NAME ALIAS FILE ATTEMPT` | Exports a specific positive-numbered stored attempt to HTML | exported: basename |
| `cohort NAME FILE` | Writes UTF-8 CSV of all attempts ordered by alias and attempt | rows: count |

Exit 0 means the operation succeeded, including a submitted answer with flagged checks; inspect report.review_count for these. Exit 2 means invalid arguments, invalid data or a handled database/file error. Error text is written to stderr; usage errors print argparse help. The separate historical command `python gridsurvey.py MANIFEST [--csv]` provides legacy JSON or CSV output and returns 0 for no review issues, 1 for review flags, or 2 for handled input errors. `package.py OUTPUT.zip` creates a new ZIP only and prints its SHA256. Do not run the package builder with a class database or existing file as its output.

## Exact input and result schema

Exercise: object with exactly these required fields:

- unit: string of 1–16 ASCII letters (e.g. cm).
- unit_per_grid_step: positive decimal string.
- allowed_area_error: nonnegative decimal string; expressed in squared output units.
- outlines: array of 1–20 unique objects; each requires id (1–48 ASCII alphanumeric/underscore/hyphen characters, starting alphanumeric), vertices (3–256 distinct ordered pairs, no repeated closing vertex), integer_grid_audit (Boolean true/false). Vertex coordinates must be decimal strings with absolute value at most 100. All native numeric input strings accept at most nine integer digits and optional decimal point followed by one to six fractional digits; no exponent, slash fraction, whitespace, or JSON numeric literals. Simple concave or convex polygons are allowed for area; the optional integer lattice audit is only applicable to strictly convex integer-coordinate polygons. Each JSON file is limited to 1,000,000 bytes.

Minimal runnable lesson:

```json
{
  "unit": "cm",
  "unit_per_grid_step": "0.5",
  "allowed_area_error": "0.05",
  "outlines": [
    {"id":"triangle","vertices":[["0","0"],["3","0"],["0","2"]],"integer_grid_audit":true}
  ]
}
```

Answer JSON must be an object mapping every declared outline ID exactly once to a nonnegative decimal string; no extra IDs. Example: `{"triangle":"0.75"}`. JSON duplicate keys are rejected. Save the lesson as mini.json and answers as mini-answer.json; run:

```
python lab.py mini.sqlite init
python lab.py mini.sqlite exercise example mini.json
python lab.py mini.sqlite handout example mini-handout.html
python lab.py mini.sqlite submit example learnerA mini-answer.json
python lab.py mini.sqlite feedback example learnerA mini-feedback.html 1
python lab.py mini.sqlite cohort example mini-cohort.csv
```

For the bundled two-outline demo, the first submit returns exercise lesson1, alias learnerA, attempt 1 and the following report fields (actual stdout, shown compactly):

```json
{
  "area_unit":"cm^2",
  "manifest_sha256":"186e58cca983fafb10436ae4c536c3955aa64f38d3c523e0618334893b1f1ef5",
  "outlines":[
    {"computed_area":"4","grid_audit":{"boundary_points":16,"grid_area_equal":true,"interior_points":9,"method":"independent_half_plane_enumeration"},"id":"square-cutout","issues":[],"recorded_area":"4","scaled_centroid":["1","1"],"signed_area_difference":"0"},
    {"computed_area":"3/4","grid_audit":{"boundary_points":6,"grid_area_equal":true,"interior_points":1,"method":"independent_half_plane_enumeration"},"id":"triangle-sample","issues":["recorded_area_outside_tolerance"],"recorded_area":"81/100","scaled_centroid":["1/2","1/3"],"signed_area_difference":"3/50"}
  ],
  "review_count":1
}
```

manifest_sha256 hashes the canonical combined lesson and supplied answers consumed by the native engine, not the output HTML or the raw learner JSON. The output uses exact rational strings even though input requires decimal strings. grid_audit is null if not requested or not applicable; otherwise it is an object with the keys shown above. method is either independent_half_plane_enumeration or formula_consistency_only for larger enumeration work. issues lists native check names; review_count counts outlines with one or more issues, not issue occurrences. The second bundled attempt has review_count 0 and a triangle difference of 0; the final CSV is:

```csv
alias,attempt,outlines,flagged
learnerA,1,2,1
learnerA,2,2,0
```

## Selecting the workflow, operating limits and troubleshooting

- Use the Lab for a persistent classroom exercise with teacher handouts and multiple attempts; original GridSurvey for a one-off native survey or automation-oriented raw CSV. Use another geometry tool for curves, holes, multiple disconnected regions, or physical calibration.
- If an exercise name already exists, create a new name for the next revision. A repeat submit intentionally appends an attempt; check the returned attempt number before exporting.
- If SQLite reports database missing, use the original database path or initialize a new classroom. If database locked, finish the other local command before retrying. A command that failed after creating an output may leave that file behind; inspect it and choose a new filename.
- If the program refuses an export, check that the parent directory exists and output name is new. It deliberately never overwrites existing files.
- If a polygon is invalid, inspect ordering, duplicate closure, degeneracy and crossings. The vertex labels can crowd on dense diagrams; split dense exercises into simpler classroom outlines where appropriate. Printed length is never the graph scale.
- If a review flag reads integer_grid_not_applicable or convex_integer_grid_not_applicable, the area calculation may still be valid; disable the optional lattice check in a new exercise if inappropriate. Other native flags are grid_counts_disagree, grid_methods_disagree and recorded_area_outside_tolerance.
- The area tolerance is inclusive at its boundary. This is a teacher's worksheet feedback tool; flags provide checks, not grading or learner assessment.
- Single local workflow, no accounts or authorization separation. There is no live collaboration, browser-hosted input, built-in encryption, physical surveying or calibration. The static handout and feedback can be printed; no physical or accessibility certification is implied.

## Local privacy, backup and recovery

Use fictional/non-identifying aliases. The DB and feedback/CSV exports contain answers and history in plaintext, so place them in a user-controlled folder, keep permissions as private as possible, and do not publish them with the source. The teacher decides who receives individual feedback. The handout excludes computed answers but the authored source lesson coordinates are intentionally sufficient to derive them.

To back up the class, close all running Lab commands, copy class.sqlite to a separate private location and retain the versioned source ZIP and any required exported reports. Alternatively use SQLite's standard-library backup API (paths below must be new and under your control):

```
python -c "import sqlite3; a=sqlite3.connect('class.sqlite'); b=sqlite3.connect('class-backup.sqlite'); a.backup(b); b.close(); a.close()"
```

To restore, work on a separate copy of the backup; pass that copy as DB to the cohort command with a fresh output filename to confirm readability. SQLite history is not encrypted, signed, or protected from a person editing the database outside Lab. There are no built-in deletions; apply your own institution's local retention rules to the DB and exported copies when finished.

## Project lineage and contribution

See PROVENANCE.md for exact original source URL, commit, Git blob and SHA-256. The Rivers Era source is at https://github.com/mitty93-lang/TheRiversEra. Original and new terms are distributed together, with the original MIT grant limited to its original scope. The canonical custom grant is https://github.com/mitty93-lang/NULLIFY/blob/15fde816d4314370b74ec3b3bab9c890cae1742f/LICENSE-SYNTHICSOFT-ATTRIBUTION. Keep the attribution and original notices intact when redistributing. Contributions should include a reproducible classroom scenario and preserve the original native regression tests; do not include real learner records.
