# ATHOS Ferrers Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. The Rivers Era, educational combinatorial mathematics programme.

A complete offline classroom worksheet for integer partitions represented as Ferrers diagrams. Choose a small fictional total and row/column limits, enumerate every fitting diagram, turn each one sideways by mathematical conjugation, inspect its largest upper-left square, and compare unrestricted self-conjugate diagrams with distinct odd partitions. The report retains every diagram, its row strings and conjugate, the exact count distribution and independently checked count identities. No allocation, scheduling, physical layout, operational planning, or optimization problem is modeled.

The original PartitionWitness counts unordered decompositions from allowed positive parts. CombIndex covers subset rank and unrank, QuotaLoom covers apportionment, and TileCount covers grid domino puzzles. Ferrers Studio adds a different combinatorial teaching workflow: shape enumeration, conjugation bijection, Durfee-square distribution and diagonal-hook correspondence, using the exact original count engine as an independent cross-check.

## Installation and use

Extract into a writable local folder. Python 3.10+ standard library only. No internet, account or service. Use py -3 on Windows if needed.

    python -B ferrers.py study EXAMPLE.json report.json
    python -B ferrers.py verify report.json ACTUAL_SHA256

Use the digest printed by study. Open report.json in a text editor or JSON viewer. The included EXAMPLE-REPORT.json has SHA-256 09b10bad70ad3adfa58e1caaf503acfa1d0515676b76802880707ec0f959b8db. Always use a fresh report path.

Example case-rectangle has total 5, max two rows and four columns. Of seven unrestricted partitions, exactly two fit: [4,1] and [3,2]. Their conjugate partitions are [2,1,1,1] and [2,2,1], fitting the opposite four-row two-column rectangle. One has largest upper-left square side 1 and the other side 2. The case-square studies total 9 within four by four bounds. The case-empty studies total zero: one empty partition, empty diagram and conjugate, square size zero and one empty distinct-odd partition. Impossible rectangles have zero fitting diagrams rather than an invalid input.

## Create a worksheet

    {"schema":"athos.ferrers.lesson.v1","cases":[{"id":"case-toy","total":4,"max_rows":2,"max_columns":3}]}

Save as toy.json and run study toy.json toy-report.json. A report includes each fitting diagram and its transpose. The root fields are exactly schema,cases. Between 1 and 8 cases. Each case has exactly id,total,max_rows,max_columns. Unique id uses case- plus a lowercase letter and up to 29 lowercase letters/digits/hyphens. total is an integer 0–16; limits are integers 1–16. Booleans, floats, negative values, unsupported fields, duplicate keys, malformed JSON and files exceeding 32 KiB reject. Only dimensionless abstract classroom integers.

## Mathematics and output interpretation

A partition is a nonincreasing list of positive integers summing to the total; zero has the empty list. Draw one row of cells for each part. Conjugation swaps rows and columns, so the count fitting an r-by-c rectangle equals the count fitting c-by-r. The report lists every fitting diagram in deterministic descending recursive order. A row of hash symbols is a visual representation of its length, not an image or physical dimension. The largest Durfee-square side k satisfies that the kth row has at least k cells; the distribution counts fitting partitions by this side.

The full unrestricted self-conjugate list is separate from the rectangle-constrained list. A self-conjugate partition is unchanged by transposition. Its diagonal hooks consist of a diagonal cell, cells to its right in that row, and cells below it in that column. Hook lengths are distinct positive odd integers that sum to the total. The report constructs this mapping for every unrestricted self-conjugate partition and checks the count against the exact original distinct-odd decomposition count. The tests independently recover the complete odd-partition set. The unrestricted all-partition count is also checked with exact preserved native PartitionWitness. No sampling approximation.

The canonical JSON report includes exact original lesson bytes in base64, SHA-256 of source, current engine and retained original engine, ordered cases, all fitting rows and transposed rows, counts, distributions and unrestricted diagonal-hook mappings. study exclusively creates a fresh file after successful validation; verify reads a regular local report <=1 MiB, checks the separately retained SHA-256 pin, recomputes from embedded exact source, and compares full canonical bytes. An altered record with a newly supplied digest still fails the replay check. A digest is an integrity reference, not a signature. Exit 0 success, exit 2 malformed lesson, file error or replay failure. No external data or sensitive inputs.

## Tests and provenance

    python -B -m unittest -v
    (cd upstream && python -B -m unittest -v)
    sha256sum -c SHA256SUMS
    python -OB package.py NEW.zip

Five native integrated tests and three unchanged original tests. Independent oracle enumerates all 65,536 ordered compositions across totals 0–16, deduplicates partitions, compares 915 individual partitions with independent cell-set transposition and diagonal geometry, 68 rectangle lesson cases, exact diagonal hook set to distinct odd partition set, examples, malformed inputs, actual CLI replay and repinned changed report rejection. Optimized package omission test rejects missing mandatory entrypoint. The entire original source tree is preserved and its deterministic rebuild matches the canonical original public archive. No physical or operational validation.

See PROVENANCE.md, NOTICE, MIT LICENSE and canonical LICENSE-SYNTHICSOFT-ATTRIBUTION.
