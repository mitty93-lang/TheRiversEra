# ExtremaCards Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

Offline fictional classroom number-strip authoring, student worksheet and teacher key. Find every tied smallest and largest filled slot, rather than just one occurrence; explicit blanks differ from zero. No actual charts, dates, records, grading, forecasting or media.

## Install and run
Python 3.10+ standard library; extract to an ordinary writable local directory. No dependencies, accounts or network.

    python -B studio.py review examples/lesson.json
    python -B studio.py build examples/lesson.json lesson.zip
    python -B studio.py verify examples/lesson.json lesson.zip

Open worksheet.txt and answer-key.txt separately in a plain text editor from extracted packet. Teachers may print them themselves; no automatic printing. Report JSON gives minimum, maximum and spread as JSON integers for filled strips, or null for entirely blank strips. The one-based position lists contain decimal strings, exactly as the original source comprehension returns them; both lists are empty for entirely blank strips. Keep source JSON independently; exact replay is integrity rather than authentication.

## Authoring and architecture
Exact JSON keys title and cases; title trimmed printable 1–100 characters. Cases list 1–32, each exact id (exact card-[0-9]{1,2} pattern, unique one/two decimal digit suffix; card-0 and card-00 are distinct valid IDs) and row (1–8 signed integer slots from -4 to 4 or null for blank, no booleans). No extra or duplicate keys. Input max 16,000 bytes. The source is validated, filled positions are enumerated without compacting, min/max calculated among actual integers, and original exact ChartTeller extrema-position comprehension runs for each. Spread is max minus min. A singleton or all-equal filled row has zero spread and every filled position appears in both lists; an entirely blank row has null minimum, maximum and spread, empty lists and false constant_filled. Zero is filled. The example [3,null,-2,3,-2,0] has minimum -2 at 3 and 5; maximum 3 at 1 and 4; spread 5, five filled, one blank. This is abstract signed-number arithmetic.

review SOURCE writes report to stdout only; build SOURCE OUTPUT creates a fresh local ZIP with source.json, report.json, worksheet.txt, answer-key.txt and manifest.json; verify SOURCE PACKET compares all bytes to exact reconstruction. Exit 2 on invalid or altered input/output or an occupied path, 0 on success. Choose a fresh filename; never edit the independently retained original. Text titles remain literal, no generated HTML or active resources.

## Qualification and rights

    sha256sum -c SHA256SUMS
    python -OB -m unittest -v
    python -OB package.py rebuilt.zip

Tests compare 55,986 invented signed/blank strips against pairwise reference inequalities, plus exact examples, malformed/literal controls, occupied output, rehashed altered packet and strict manifest omission/nonregular cases. Rebuild requires same compression library, deterministic member inventory and normalized metadata. Original ChartTeller source-only pure comprehension, MIT NOTICE and canonical attribution license preserved; see PROVENANCE.md. No external publication in this candidate.
