# ATHOS ZigzagEnds Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Purpose

An offline classroom worksheet for alternating arrangements of numbered cards. The first comparison is up (1 < 3 > 2...) or down (3 > 1 < 2...). A learner can see how many arrangements share each first/last pair, examine the count margins and select an exact zero-based lexicographic example within one endpoint class. Empty classes and out-of-range requested examples are explicit. This extends original ZigzagWitness, which counts all alternating permutations and retrieves a global index, with endpoint-conditioned counts and local retrieval. It is distinct from previous partition-diagram, interpolation and polynomial algebra exercises. Only abstract educational integers are in scope.

## Installation and example

Extract the ZIP into a local directory. Python 3.10+ standard library, no dependencies. On Windows use py -3 in place of python.

    python -B zigzagends.py study EXAMPLE.json report.json
    python -B zigzagends.py verify report.json <exact digest printed by study>

For a five-card up-first arrangement, there are 16 orders. The class beginning 1 and ending 3 has two: [1,4,2,5,3] and [1,5,2,4,3]. Request indices 0 and 1 to recover them. The class beginning 5 and ending 1 is empty. A single card has one arrangement in either direction. Its endpoint class index 0 exists; index 1 is unavailable. Edit a copy of EXAMPLE.json to make a fresh lesson and select a fresh output filename. No original source is modified.

Minimal source:
```json
{"schema":"athos.zigzagends.lesson.v1","cases":[{"id":"case-mini","size":3,"direction":"up","requests":[{"first":1,"last":2,"index":0}]}]}
```
The result matrix is [[0,1,0],[1,0,0],[0,0,0]], total 2. The requested example is [1,3,2]. Rows denote first values, columns last values, both indexed from value 1. Request indices start at zero.

## Input and mathematical method

UTF-8 JSON input up to 32 KiB; object has exactly schema and cases. 1–8 cases with distinct IDs matching case- followed by a lowercase letter and up to 29 lowercase letters, digits or hyphens. Each case has id, size (integer 1–9), direction (up or down) and requests (0–16). Each request has first, last (integer card values 1 through size) and index (integer 0–1,000,000). Duplicate requests and malformed fields are rejected. The conditional class count may be zero. Out-of-range requests within input bounds remain valid study questions with unavailable response.

The original exact counting table supplies the unrestricted total and first-value marginal. The new exact recursion fixes the final card and counts alternating continuations by remaining-card subset, previous card and next direction. The empty subset contributes one precisely when the previous card is the required last card. To select a conditional index, visit feasible next cards in ascending order and subtract whole branch counts until the requested branch is reached. This is lexicographic retrieval within the selected endpoint class, not global indexing. Matrix row sums and total must agree with original native ZigzagWitness on every study. Column sums provide the independent last-card marginal. No random sampling or approximate probabilities.

## Output and replay

The deterministic JSON report contains schema, credit, source_base64, source_sha256, engine_sha256 and zigzagwitness_sha256. Each case includes id, size, direction, total, counts_first_by_last (square integer matrix), first_counts, last_counts, native_first_permutation (global earliest original-native order), and requests. Each request reports first, last, index, count, status (selected or unavailable), and permutation (integer list or null). The source is embedded exactly in base64 for replay. Verify first checks its independently retained report SHA-256, then recomputes every byte from the embedded source and local exact source version. It is a replay check, not a digital signature or identity claim. Exclusive output creation prevents overwrite. Invalid input, bad pin or changed semantics exit 2; successful study and verify exit 0. A valid unavailable worksheet answer still exits 0. Use fresh filenames; restore trusted exact source files if verification fails.

## Qualification, package, rights

    python -B -m unittest -v
    sha256sum -c SHA256SUMS
    python -OB package.py another.zip

Independent literal permutations for sizes 1–8 in both directions compare every matrix cell and every conditional lexicographic example. Native original tests can be run with Python unittest inside a disposable copy of upstream/. Optimized packaging requires the complete fixed allowlist and parent/license pins. Root manifest regenerates from that complete allowlist and cannot omit the entrypoint. Fixed ordering and metadata produce the same archive bytes on the same runtime/compression implementation.

Original ZigzagWitness ZIP and all original files (including MIT terms and author notice) are preserved read-only in this release. The new first-party implementation uses the canonical additional Synthicsoft attribution license. See PROVENANCE.md for exact public source, archive and source digests. Examples are abstract card numbers only; no operational, security, wagering, physical or device use.
