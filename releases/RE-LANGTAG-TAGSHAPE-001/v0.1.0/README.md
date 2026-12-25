# TagShape Cards Studio v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

Offline invented notation worksheet for identifying token roles and letter case in a deliberately limited hyphen-separated core-tag shape. Learners look at authored text cards, distinguish lexical shape, script-like and region-like roles and variant-like tokens, and calculate a case-spelling form. This is a syntactic exercise based on exact TagProvenance patterns, without any registry lookup or claim about real language, locale, standards validity, aliasing, translation or actual metadata. Distinct from NormalizationCards Unicode composition and ParallelOrder document alignment.

## Start
Python 3.9+ standard library. Extract:
```
python -B tagshape.py build EXAMPLE.json lesson.zip
python -B tagshape.py verify EXAMPLE.json lesson.zip <printed-sha256>
```
Fresh local ZIP output only. Exact replay rebuilds from independent source and matches all packet bytes plus supplied pin. Same Python/ZIP implementation recommended. No network/registry/account.

## Input
Strict UTF-8 JSON <=64 KiB. Exact schema rivers.tagshape.lesson.v1, title printable trimmed1–120, cards list1–32. Each card unique lowercase ASCII id (letter then letters/digits/hyphens,1–32 chars) and text printable ASCII1–64 chars. Invalid shapes are part of exercises; other invalid envelopes rejected. Use invented notation only.
```json
{"schema":"rivers.tagshape.lesson.v1","title":"Invented notation","cards":[{"id":"one","text":"QQ-aBcD-987-aBCDe"}]}
```

## Method and report
Original TagProvenance syntactic patterns and core role/casing branch retained exactly; no registry data/function. Lexical tokens 1–8 ASCII alphanumeric joined by hyphens; core begins with 2–8 letters, then optional four-letter script role, optional region role of two letters or three digits, then variants (5–8 alphanumeric or four starting digit). Case spelling language lower, script title, region upper, variants lower. Duplicate case-folded variant rejected as duplicate-variant. x- prefix yields private-use shape label; outside other core placements yields outside-core-profile, bad token syntax invalid-tag-tokenization. Parsed shape yields parsed-core-shape, never actual registry validity. Example QQ-aBcD-987-aBCDe has roles language/script/region/variant and case spelling qq-Abcd-987-abcde. Empty/nonparsed cases no role spelling. This limited notation exercise does not implement all standards extensions or interpret any real language.
Packet entries lesson.json exact source, report.json, worksheet.txt literal unanswered, separate answer-key.txt, manifest.json four payload hashes. Report schema rivers.tagshape.report.v1, title, credit, source_sha256, cards (id, text, shape_status, roles ordered role/spelling objects, case_spelling string or null). Plain text does not render authored markup.

Regular local input/verify files only; no symlink. Shared8 MiB packet ceiling before write. Exit0 success, exit2 malformed envelope or mismatch. Retain source, packet and printed pin. No actual tags modified, metadata imported, external actions or real data.

## Qualification/rights
`python -OB -m unittest -v test_tagshape`: exact native source-fragment pins, 120 independent role/casing shape reference cases, sample private/duplicate/invalid, malformed input, literal worksheet separation and actual CLI replay/cap. Original MIT/NOTICE and canonical attribution preserved. Full parent source referenced only, not bundled; no IANA registry or actual data.
