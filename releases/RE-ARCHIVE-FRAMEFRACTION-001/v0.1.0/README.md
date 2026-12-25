# FrameFraction Cards Studio v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

Offline invented complete-group arithmetic cards. Learners divide an authored token count by group width, identify complete groups and remainder, and for complete grouping calculate exact fractional interval at an authored abstract rate. This is a classroom exercise from PCMLedger's original complete-frame count and rational duration formula; no audio files, media extraction, music, signal, rendering, hardware, real measurements or playback. Distinct from FractionNeighbors (adjacent rational order), ClockCards (UTC offsets) and GrayStep (numeric grid rounding).

## Quickstart
Python 3.9+ standard library. Extract:
```
python -B framefraction.py build EXAMPLE.json lesson.zip
python -B framefraction.py verify EXAMPLE.json lesson.zip <printed-sha256>
```
Fresh .zip output only; no overwrite. Replay reconstructs all bytes from trusted original source and matches expected supplied SHA256. Same Python/ZIP implementation recommended. No network or account.

## Input
Strict UTF-8 JSON up to64 KiB; exact schema rivers.framefraction.lesson.v1, printable trimmed title1–120 characters, cases list1–32. Each exact case id unique lowercase ASCII letter then letters/digits/hyphens,1–32 chars; integer tokens0–120, width1–12, rate1–20. No Boolean, float, duplicate or extra fields. All invented units, no actual records.
```json
{"schema":"rivers.framefraction.lesson.v1","title":"Invented group arithmetic","cases":[{"id":"full","tokens":24,"width":4,"rate":5}]}
```

## Method and outputs
Compute quotient and remainder of tokens/width. If remainder zero, the original PCMLedger arithmetic gives complete frame-count as integer division and exact fraction count/rate. If remainder nonzero, show complete groups/remainder but interval null; the stated total is not a complete grouping. Zero tokens is complete with interval0. Example24/4=6 full groups, rate5 gives6/5; 25/4 gives6 complete and remainder1, interval held. No actual time, frame/audio data or playback is inferred.
Packet entries lesson.json exact source, report.json, worksheet.txt unanswered, separate answer-key.txt, manifest.json four payload hashes. Report schema rivers.framefraction.report.v1, title, credit, source_sha256, native_fragment_sha256, cases. Each row id/tokens/width/rate, complete_groups (integer), leftover(integer), status complete/incomplete and interval_exact (fraction string or null). Literal plain text worksheets do not render authored markup.

Regular local input and verify files only; reject symlink. Shared8 MiB packet cap before writing. Exit0 success, exit2 malformed/mismatch. Keep source and packet with printed pin. No external action, actual material, physical device or file-format validation.

## Qualification and rights
`python -OB -m unittest -v test_framefraction`: exact two-line original fragment pin, 1,640 independent repeated-subtraction and repeated-fraction-sum witnesses, sample, invalids, literal answer separation, exact CLI replay and cap. Original MIT/NOTICE and canonical creator attribution retained; full parent source linked only, no WAV parser/access or original media files.
