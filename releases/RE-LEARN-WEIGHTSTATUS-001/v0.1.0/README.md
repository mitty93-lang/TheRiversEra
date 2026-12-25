# WeightStatus Cards Studio v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

Offline elementary weighted rational arithmetic worksheet for invented number cards. Each authored group has a numeric weight, and cards have states filled, zero, blank or omit. Compare denominators and normalized contributions when blanks are omitted versus when they are counted as zero. A zero is included in both; an omit is excluded in both. No actual gradebook, student, assessment, performance claim, target-score solver or decision. Distinct from PercentileCards empirical rank and PartitionTiles variance arithmetic.

## Quick start
Python 3.9+ standard library. Extract locally:
```
python -B weightstatus.py build EXAMPLE.json lesson.zip
python -B weightstatus.py verify EXAMPLE.json lesson.zip <printed-sha256>
```
Fresh output only; no overwrite. Verify rebuilds and compares all packet bytes from independent original input and checks supplied pin. Same Python/ZIP implementation recommended for archival replay.

## Input
UTF-8 JSON <=64 KiB, exact fields schema=rivers.weightstatus.lesson.v1; printable trimmed title 1–120 characters; groups list1–8. Each group has unique lowercase ASCII id 1–32 characters (letter then letters/digits/hyphens), integer weight0–100 (sum exactly100), cards list0–12. Card fields state, capacity, and value only when filled. States filled (given value), zero (included at zero), blank (two conventions), omit (always excluded). Capacity positive ≤50, filled value nonnegative ≤capacity. Values are integers or strings of 1–2 decimal digits with optional positive 1–2 digit denominator, e.g. "3/2". No booleans/floats/extras/duplicate fields, no names, dates or actual records.
```json
{"schema":"rivers.weightstatus.lesson.v1","title":"Invented arithmetic","groups":[{"id":"a","weight":100,"cards":[{"state":"filled","capacity":3,"value":"1/2"},{"state":"blank","capacity":3}]}]}
```

## Report and arithmetic
Packet entries exact lesson.json; report.json; plain worksheet.txt; separate answer-key.txt; manifest.json (four payload SHA256 hashes). Report has schema, title, credit, source_sha256, conventions (blank-omitted and blank-as-zero). Each convention has total_percent (exact rational or null if no positive active weight), group rows from original weighted arithmetic (group, configured_weight_percent, points_earned, points_possible, group_percent, active_weight_percent, contribution_points). Row number fields have decimal display and exact rational; group_percent null when denominator zero. Active weight = configured weight ×100 divided by sum of weights of groups with positive denominator; contribution = group percentage × active weight /100. Total = sum of contributions where positive active weight exists; null otherwise. In sample, amber/blue/violet weights60/30/10; blank-omitted numerator/denominator8/10 and3/10, violet excluded and active weights renormalize; total190/3 percent. Blank-as-zero gives 33 percent. No grade or actual performance meaning.

Regular local inputs only, no symlink input or verification files. Shared8 MiB packet cap before writing. Exit0 success, exit2 invalid/mismatch. Retain source, packet and printed pin; plain .txt worksheet/answer intentionally do not render markup.

## Provenance/tests
`python -OB -m unittest -v test_weightstatus`: exact pure native fragment pins, 384 independent arithmetic conventions and all five row fields, example, no-answer worksheet, invalid input and actual CLI replay. Original GradeLens weighted arithmetic only, no gradebook loading, target calculation, real records or scoring workflows copied. Original MIT/NOTICE and canonical attribution preserved. See PROVENANCE.
