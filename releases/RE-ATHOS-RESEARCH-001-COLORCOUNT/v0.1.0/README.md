# ATHOS ColorCount Cards v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Purpose and intended users

A local elementary combinatorics worksheet for invented red, blue and green numbered paper cards. Teachers author the count of each color and an explicit subset size; learners calculate the number of unordered distinct labeled-card subsets for each possible color-count triple, then reconcile the totals and group counts by one color. This teaches combinations, multiplication and addition of counts, not selecting actual objects, probability, wagering, random draws, optimization, real records, network or models. Distinct from PartLength integer summands, SumTiles signed tuple sums and CombIndex ordering/ranking, because the output groups a tiny set's labeled subsets by three color compositions and exact count factors. Original LotDraw contributes only ordinary binomial factors, not its sampling/threshold program.

## Run locally

Extract to writable folder. Python 3.10+ standard library; Windows use py -3; no accounts/dependencies/network.

    python -B studio.py review examples/lesson.json
    python -B studio.py build examples/lesson.json lesson.zip
    python -B studio.py verify examples/lesson.json lesson.zip

Open worksheet.txt separately for learners, answer-key.txt for teachers. Example 2 red,2 blue,1 green, subset size2 has 10 unordered subsets. Color composition (1,1,0) has 2×2×1=4, (2,0,0) has1 and (0,0,2) is impossible, not listed. Group by red count: zero red has3 subsets, one red6, two red1. Extra examples include an absent color and subset size0 (one empty subset). No actual random operation is performed.

## Author a lesson

Strict UTF-8 JSON exact fields title, cases. Title trimmed printable1–100. Cases1–24, each unique id card- followed by1–2 ASCII digits, colors exact red/blue/green keys each integer0–4, at least one card total; subset_size integer0 through sum of colors. Boolean/floats, unknown/duplicate fields, invalid bounds and malformed data rejected; input ≤16KB. All values are invented small integers. Individual cards are logically distinct even if the same color. No actual cards/records identified or chosen.

## Architecture and arithmetic

Authored color counts → exact parent-fragment verification → enumerate only feasible integer compositions whose three counts sum to declared subset size → multiply three binomial factors → sum total → group by each color and compare against the verbatim original count identity for that color versus the other two combined. If any arithmetic identity differs, hold. The table contains every feasible composition in deterministic ascending red,blue,green order, each factor and product. Binomial C(n,k) counts unordered k subsets of n distinct labels; C(0,0)=1. The grand total equals C(total cards,subset size). Each color's grouped count distribution reconciles with C(color cards,count)×C(other cards,remaining count). No probability, thresholds, ranking, random draw, optimizing or recommending a particular composition.

## Commands and packet

review SOURCE prints JSON read-only; build SOURCE OUTPUT writes new exclusive local ZIP; verify SOURCE PACKET regenerates exact bytes from independently saved source and refuses any different bytes. Packet includes source.json exact input, report.json composition factors/totals and grouped counts, worksheet.txt blank arithmetic prompts, answer-key.txt complete exact solution, manifest.json payload hashes. All outputs inert .txt/.json; no active documents, external URLs, automatic prints or actual object operations. Existing output not overwritten, source never changed. For a revision retain trusted source independently and use fresh paths. No DB/service or background process. Exit0 success, exit2 malformed input, nonregular source, occupied/missing output or replay mismatch. Digest is reproducibility evidence, not authentication. Match runtime/compression library to reproduce byte-exact documents.

## Qualification and rights

    sha256sum -c SHA256SUMS
    python -OB -m unittest -v
    python -OB package.py fresh.zip

Native actual CLI and 874 independent tiny authored color-count/size cases and 29,790 literal labeled-subset membership witnesses, exact empty/absent-color and full composition boundaries, strict invalid/Boolean/literal controls, rehashed packet and optimized manifest nonregular/omission guards. Original tranche and LotDraw remain unchanged; only the verbatim count assignment fragment with original MIT/NOTICE and canonical added-work license retained. See PROVENANCE.md. Private candidate.
