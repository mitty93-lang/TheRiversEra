# ContrastWeave Revision Review Workshop v0.2.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

**The Rivers Era · RE-ACCESS-002.** A local educational workbook compares two fictional color-token manifest editions. The original ContrastWeave checks declared foreground, background and optional canvas color stacks in each declared theme. This additive workshop aligns exact theme and pair IDs, distinguishes newly added/removed comparisons from changed declarations, and reports numerical direction and threshold transitions only for an unchanged declaration. It is a retrospective reading exercise, not optimization, design recommendations, rendered browser inspection or accessibility certification.

## Run locally

Python 3.10+ standard library only; extract into a private writable folder. No network, account or installed packages. Use python3 or py -3 as needed.

    python -B review.py report before.json after.json
    python -B review.py export before.json after.json study.zip
    python -B review.py verify before.json after.json study.zip

Syntax review.py MODE BEFORE AFTER [ARCHIVE]. MODE report prints complete JSON; export creates a fresh ZIP; verify reconstructs and compares exact archive bytes. Archive argument required for export/verify and forbidden for report. Successful completed review exits 0 even if a comparison is below threshold. Invalid data, inconsistent input or archive mismatch exits 2; stdout absent on rejection. Open review.html from exported ZIP for a static labeled table, summary.csv for tabular reading, and review.json for full declaration/measurements and original native outputs. Exact before.json and after.json bytes are included alongside those three views, plus SHA256SUMS.

The supplied example covers default/night themes, adds a third theme, removes a pair, adds a pair and changes one rule. Default text changes from below to meeting the declared threshold; night text remains meeting it. Badge has a changed rule in both common themes and is labeled declaration-changed with no inferred comparison. In total: 5 added, 2 removed, 2 declaration-changed, 2 same-declaration comparisons.

## Minimal runnable example

Save the following exact complete JSON literals as mini-before.json and mini-after.json:

~~~json
{"tokens":{"paper":"#FFFFFF","ink":"#777777"},"pairs":[{"id":"text","foreground":"ink","background":"paper","rule":"aa-text"}]}
~~~

~~~json
{"tokens":{"paper":"#FFFFFF","ink":"#767676"},"pairs":[{"id":"text","foreground":"ink","background":"paper","rule":"aa-text"}]}
~~~

Run:

    python -B review.py report mini-before.json mini-after.json

The resulting review contains exactly one comparison; excerpt of the actual output:

~~~json
{"alignment_counts":{"same-declaration":1},"comparisons":[{"theme":"default","pair":"text","alignment":"same-declaration","ratio_direction":"higher","threshold_transition":"below-to-met"}]}
~~~

The full output also supplies native ratios, declared roles, actual token colors, input hashes and a receipt hash. Display ratio rounding is separate from the native unrounded threshold test.

## Input schema and architecture

Each input is an explicit regular local UTF-8 JSON file (BOM accepted), maximum 128 KiB (131,072 bytes). Symlink inputs reject. Top-level tokens and pairs required; themes optional. This workshop limits each manifest to 1–64 tokens, 1–64 pairs, up to 8 override themes; default is reserved. Token keys, pair IDs and override theme names use original native label grammar (1–80 ASCII letters, numbers, dots, underscores, spaces, hyphens; not all whitespace). Token values are #RRGGBB or #RRGGBBAA. Pair objects have unique id, foreground token name, background token name, rule, optional canvas token name. A translucent background requires an explicit opaque canvas; foreground is composited over the effective background using the unchanged native method. Themes override declared token values only. Rules are aa-text (4.5), aa-large-text (3), aaa-text (7), aaa-large-text (4.5) and aa-nontext (3). The reviewer chooses the rule; no inference of text size, exemptions, real adjacency or design role occurs. Duplicate JSON members, undefined tokens and invalid values reject.

    exact two local JSON files
      -> unchanged original per-snapshot native audit
      -> exact union of (theme, pair ID) coordinates
      -> compare foreground/background/canvas role names and rule
      -> same-declaration direction / transition; changed and absent labels separately
      -> JSON / static labeled HTML / summary CSV
      -> deterministic ZIP / exact verification

## Output field reference

Top-level schema contrastweave.revision-review.v1; credit fixed author string; before_sha256 and after_sha256 are exact input-byte SHA-256 digests; before_native and after_native are unchanged native audit outputs with schema_version, audit name, total failures, per-theme failures and rows. Each native row includes id, criterion reference, rule, min_ratio, unrounded binary floating-point ratio, display_ratio rounded to two decimal places, and passes computed from the unrounded ratio. Alignment_counts maps alignment names to emitted counts. Comparisons contains rows ordered by exact theme and pair string. Receipt_sha256 is the hash of canonical JSON before that field is appended.

Each comparison has theme, pair, before and after, alignment, ratio_direction and threshold_transition. Before/after are null for absent coordinates, otherwise declaration (foreground/background/canvas token name or null and rule), colors (declared foreground/background/canvas color strings uppercased, or null for unspecified canvas), and measurement (the unchanged native row). Declaration equality compares those four role/rule fields exactly. Same-declaration means all four agree; added and removed identify absent before and after; declaration-changed identifies different roles or rule. Same-declaration has ratio_direction higher/lower/same based on native unrounded ratios, and threshold_transition met-to-met, met-to-below, below-to-met or below-to-below. Other alignments use null for both comparison fields; their independent measurements remain available. A changed color token can still have the same role declaration, so it is valid to compare that declared coordinate. No pair matching by similarity or design recommendations.

Summary CSV includes theme/pair, alignment, before and after rule/display ratio/pass status, numeric direction and threshold transition. Potential formula-like theme/pair text receives a leading apostrophe in generated summary.csv only (Unicode NFKC-normalized leading =,+,-,@ after removing leading whitespace). The precise original labels remain in JSON/HTML and raw inputs are unchanged. Empty CSV values represent null. HTML has literal text, table caption and row/column headers. This is an educational labeled view, not an assessment of assistive technology.

## Privacy, exact replay and troubleshooting

Use fictional or non-sensitive local input; exported ZIP retains exact input bytes, including labels. No external services or real pages are accessed by the software. Store the two source files, generated archive, source version and runtime in a private folder, with independent backup copies and digest record. Export refuses overwrite; verify requires a normal nonsymlink file with exact reconstructed bytes. The fixed archive order/timestamps and same Python/compression runtime reproduce exact ZIP bytes. Different compression implementations may encode the same content differently; verify within the qualified runtime or verify each payload using the embedded manifest. Hashes are consistency evidence, not signatures. Rejected input exits 2; correct the explicit field or use a fresh output path.

## Tests, source and rights

    python -B -m unittest -v test_review
    (cd legacy && python -B -m unittest -v)
    sha256sum -c SHA256SUMS
    python -B package.py replacement.zip

Five new tests include 168 independent 48-digit Decimal sRGB reference comparisons across foreground/background/canvas stacks and three thresholds, native ratios within 10^-12 absolute difference, exact threshold classification and same-declaration transition; supplied scenario alignment, changing rule, CSV text handling, invalid manifest/canvas and CLI overwrite/tamper. Ten unchanged original tests pass. Floating luminance powers are not rational exact numbers; the before/after identity and deterministic report bytes are exact, while independent numerical comparison is tolerance-based as specified. All ten original files and original source ZIP are preserved unchanged with their MIT and notice. New MIT plus separate canonical Synthicsoft attribution; no source changes to legacy. See PROVENANCE.md and NOTICE.
