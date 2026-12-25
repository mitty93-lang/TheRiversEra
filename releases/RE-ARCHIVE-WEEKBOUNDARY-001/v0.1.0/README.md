# WeekBoundary Cards Studio v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

An offline classroom arithmetic study of calendar-year versus ISO week-year at December/January boundaries. Learners fill exact week counts, first Monday and calendar-label mappings; teacher key and report give exact verified results. Unlike ClockCards (time offsets) or Chronology (precision uncertainty), this is the regular deterministic ISO week-label and 52/53-week exercise. Dates are invented educational labels only; no historical events or personal records.

## Start
Python 3.9+ standard library. Extract into a local folder:
```
python -B weekboundary.py build EXAMPLE.json lesson.zip
python -B weekboundary.py verify EXAMPLE.json lesson.zip <printed-sha256>
```
Fresh local output required; no overwrite. Verify reads and compares every byte against rebuilt packet from original input plus expected pin. Same Python/ZIP implementation recommended for archival replay. No network or calendar integration.

## Input
Strict UTF-8 JSON up to 64 KiB, exact distinct fields:
```json
{"schema":"rivers.weekboundary.lesson.v1","title":"Invented year-label cards","years":[2015,2020]}
```
Schema exact; printable trimmed title1–120 characters; 1–16 distinct integer years1601–9898. No booleans/floats/unknown fields. Year range leaves neighboring years available for boundary arithmetic.

## Outputs and method
Packet includes exact lesson.json; report.json; literal worksheet.txt (no answer bits), answer-key.txt (teacher); manifest.json for four payload SHA256 hashes. Report schema rivers.weekboundary.report.v1, title and author, exact source_sha256, ordered years. Each year row gives year, week_count, week53_exists, first_monday, last_sunday, and 14 boundary_days from Dec28 through Jan10 (calendar_date, week_date, classification same-calendar-year or different-week-year). ISO week one contains Jan4, starts Monday. Original WeekLedger first_monday, to_week and from_week arithmetic is retained exactly, checks first/last inverse and every date round trip. Example year2015 has 53 weeks; first Monday2014-12-29, last Sunday2016-01-03, Jan1 2016 labels 2015-W53-5. Use standalone math only; no scheduling, real records, operational calendars, external activity or leap-second/UTC inference.

Regular local files only; symlink input/verification files rejected. Shared 8 MiB build/verify packet ceiling checked before writing. Exit0 success, exit2 invalid/mismatch. Keep original lesson, packet and printed pin together. Existing outputs unchanged.

## Qualification and source
`python -OB -m unittest -v test_weekboundary` tests exact three pure source sections, one full Gregorian 400-year cycle: 5,600 date labels, 400 year counts, 800 endpoints and expected71 53-week years, plus exact CLI replay, malformed inputs and literal worksheets. Source provenance and original MIT/NOTICE preserved; only necessary pure arithmetic excerpt included. See PROVENANCE and TEST-RESULTS. Separate independent qualification pending.
