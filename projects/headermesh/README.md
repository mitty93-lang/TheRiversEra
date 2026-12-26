# HeaderMesh v0.1.0

Find broken explicit header links in complex HTML tables before publishing a report. HeaderMesh reads a saved UTF-8 page offline and returns an ordered review of table number, source line, row, referenced header ID and header text. It exposes missing, repeated, ambiguous, out-of-table and self references. The review is an offline, read-only HTML inspection.

## Run

`python3 -I -B headermesh.py example.html`

Exit 0 means the checked explicit links resolved; exit 1 emits the report with issues; exit 2 identifies an unreadable or invalid input file without emitting JSON. Tables without any explicit `headers` declarations and empty unattributed placeholder cells are outside review. The report does not infer header relationships, test screen readers, judge the semantic meaning of a linked header, compute accessibility conformance or normalize malformed HTML like a browser. Review inferred scope and nested or malformed markup separately.

## Independent benchmark

[W3C WAI: Tables with Multi-Level Headers](https://www.w3.org/WAI/tutorials/tables/multi-level/) and [WCAG technique H43](https://www.w3.org/WAI/WCAG22/Techniques/html/H43) describe linking data cells to header IDs. Save [W3C's three-header tutorial](https://www.w3.org/WAI/tutorials/tables/examples/threeheaders/) as HTML, then run `python3 -E -s -B benchmark.py saved-w3c.html`. The offline check extracts the tutorial code and compares all 24 ordered data associations against the independently transcribed Paris/Rome, bedroom and accommodation matrix. It also checks the six explicit bedroom-header associations and zero broken targets. The decorative blank at the first corner was confirmed separately and is excluded. The W3C HTML is not bundled. The shipped HTML fixtures are original.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT; see LICENSE and NOTICE.
