# ATHOS WholeCheck Cards v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

Offline fictional elementary fraction-strip lesson authoring and teacher keys. Add small paper fraction cards and classify totals under, exactly, or over one whole. Unlike weighted averages or fraction approximation, these explicitly authored unweighted strips check equality to one and measure the separate missing or excess amount. No real allocation, probabilities, state transitions, optimization, hardware, data or records.

## Install and use
Extract to local writable directory. Python 3.10+ standard library only; no accounts, dependencies or network.

    python -B studio.py review examples/lesson.json
    python -B studio.py build examples/lesson.json lesson.zip
    python -B studio.py verify examples/lesson.json lesson.zip

Open worksheet.txt and answer-key.txt separately in a plain text editor from the extracted packet. A teacher may print manually; no printing is performed. JSON report has reduced exact fraction strings, with whole numbers expressed as integer strings and equal_whole a JSON boolean. Input fraction spellings remain verbatim in fractions list. Keep independently trusted source bytes for integrity; replay is not an authenticity signature.

## Author a lesson and method
Exact JSON keys title and cases; title trimmed printable 1–100 characters, 1–32 cases. Each has exact id matching card-[0-9]{1,2} (unique, card-0 and card-00 distinct valid IDs) and fractions list 1–6. Each fraction is a JSON string N/D with one digit numerator 0–6 and one digit denominator 1–6, numerator no greater than denominator. No bare integers, floating-point, negative, extra or duplicate keys. Input up to 16,000 bytes. Unreduced fractions allowed: 2/4 and 3/6 together exactly equal one. Original native conversions and whole comparison run on declared cards; report gives total, signed difference 1 minus total, nonnegative missing_to_one and excess_over_one (one of them always zero), category under/exact/over, boolean equal_whole. 1/2+1/3 gives 5/6 and missing 1/6; 1/1+1/2 gives 3/2, difference -1/2 and excess 1/2. Zero strip of 0/3 is under with missing 1. These are not predictions.

## Workflow and troubleshooting
review SOURCE prints exact report only; build SOURCE OUTPUT creates fresh local ZIP containing source.json, report.json, worksheet.txt, answer-key.txt, manifest.json; verify SOURCE PACKET recomputes and compares bytes. Exit 0 success, 2 invalid input, altered/occupied output or inaccessible path. Choose new path; never overwrite original. Output is literal text and JSON, no generated HTML, scripts or links.

## Qualification and rights

    sha256sum -c SHA256SUMS
    python -B -m unittest -v
    python -OB -m unittest -v
    python -OB package.py rebuilt.zip

19,607 independent common-denominator arithmetic strips tested via a different explicit integer reference, examples, invalid input, literal text, occupied paths, rehashed altered packet and strict root manifest omission/nonregular. Rebuild uses fixed inventory and normalized ZIP metadata; same compression library required. Original ChainMark pure fragments and MIT/LICENSE/NOTICE, canonical attribution grant and immutable provenance included. No external publication in this candidate.
