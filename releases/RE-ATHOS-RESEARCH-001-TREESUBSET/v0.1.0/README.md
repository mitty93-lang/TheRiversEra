# ATHOS TreeSubset Cards v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Purpose

A classroom combinatorics worksheet for comparing all n−1-edge subsets of a tiny invented undirected graph. Learners count components in each finite edge subset and classify whether it is an unweighted spanning tree. The answer key counts each category and independently confirms the total through exact determinant cofactors of the invented adjacency-count matrix. No weighted edges, ranking, edge shares, operational topology, real network, routing, communication, infrastructure, applied geometry, optimization or actual data. Distinct from PartLength (integer summands), SumTiles (signed arithmetic tuples) and prior BlockProfile (groupings). This work is limited to 2–5 abstract numbered vertices.

## Run

Extract locally; Python 3.10+ standard library, Windows use py -3. No network, dependencies or account.

    python -B studio.py review examples/lesson.json
    python -B studio.py build examples/lesson.json lesson.zip
    python -B studio.py verify examples/lesson.json lesson.zip

Extract the lesson packet; use worksheet.txt for learners and answer-key.txt separately. Source example has four abstract numbered vertices with links [0,1], [1,2], [2,0], [2,3]. The four candidate subsets of size3 contain three trees and one non-tree (triangle with an isolated fourth vertex). Every deleted-row/column determinant equals3. No physical point or actual connection is represented.

## Author a lesson

Exact JSON fields title, vertices, edges. Title printable trimmed 1–100 characters; vertices integer 2–5; edges 0–10 unique unordered pairs of integers in 0..vertices−1, no loops, no duplicates even reversed, no Boolean or weight. Edge IDs 1..m correspond to authored order. Empty/disconnected examples valid, including zero candidate subsets when fewer than n−1 edges. Strict UTF-8 JSON ≤16KB; unknown/duplicate fields, invalid types and out-of-range inputs rejected. Use invented numbered labels only.

## Method

Enumerate all combinations of n−1 edge IDs, including none if m<n−1. Merge symbolic finite vertex groups for each pair to count components. A candidate is a spanning tree exactly when connected because its edge count is n−1; no traversal order or routes are output. For every example additionally build the unweighted integer matrix with diagonal incident-edge counts and −1 at adjacent off-diagonal positions; delete each row and corresponding column and compute exact determinants using original TreeCofactor's pure determinant function. All cofactor counts must match explicit finite tree count, or the exercise holds. Each subset appears once in combination order with exact component count and tree Boolean. Profile groups candidate counts by number of components. No probabilities, weighted shares, recommendations, operational decisions or applications.

## Output and recovery

review SOURCE prints JSON without creating a packet. build SOURCE OUTPUT creates fresh exclusive ZIP with source.json exact authored data, report.json all exact subset witnesses and totals, worksheet.txt blank answers, answer-key.txt exact results, manifest.json hashes. verify SOURCE PACKET regenerates complete byte-exact artifact from independent source and rejects every modification or mismatched source. Keep trusted source independently; use new paths for revisions. Plain literal text only, no external links, execution, network, automatic printing or other external effect. No database/service or background processes. Exit0 success, exit2 malformed source, invalid pair, occupied output, nonregular file, missing parent or mismatch. Checksum is integrity evidence, not authenticity. Rebuild using same runtime and compression library.

## Tests and source rights

    sha256sum -c SHA256SUMS
    python -OB -m unittest -v
    python -OB package.py rebuilt.zip

Actual CLI and 1,098 independently enumerated complete tiny graph rosters and 13,607 subset witnesses, Cayley count examples, disconnected/empty, duplicate/Boolean/out-of-range negative controls, optimized root manifest omission/symlink and altered/rehashed ZIP rejection. Original TreeCofactor v0.1.0 remains unchanged; its pure determinant function only is included verbatim with original MIT/NOTICE. Other parent routines/data excluded. Canonical additional attribution license and exact source in PROVENANCE.md. Private candidate.
