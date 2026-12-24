# ATHOS CurveSplit Polynomial Identity Workshop v0.2.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

**The Rivers Era · RE-ATHOS-RESEARCH-001, public educational mathematical tranche 1.** A local classroom worksheet for exact cubic Bernstein polynomial identities. Begin with four invented two-coordinate coefficients and a strictly ordered list of rational partition points. Use the original CurveSplit subdivision repeatedly to produce each restricted polynomial's coefficients. Show that the exact polynomial value in local parameters agrees with the original value at each declared global parameter, and check adjacent piece endpoints. The workshop is abstract rational arithmetic, no physical paths, trajectories, targeting, equipment, control, optimization or operational use.

The original CurveSplit solves one declared subdivision. This additive worksheet studies several declared intervals together, presents coefficient and sample identities in a printable table, independently compares a direct power-basis expansion, and exports exact reproducible evidence. It is distinct from earlier planar polygon geometry, interval set coverage or sampled quadrature workbooks.

## Installation and quickstart

Python 3.10+ with standard library only. Extract the source archive into a private writable folder. No packages, network or accounts. On Windows substitute py -3.

    python -B workshop.py study example.json
    python -B workshop.py export example.json lesson.zip
    python -B workshop.py verify example.json lesson.zip

Open report.html from the extracted lesson ZIP. Samples.csv contains exact rational values and labels; report.json contains full coefficients, intervals, sample identities and adjacent endpoint check. The supplied example studies a cubic with coefficients (0,0), (1,3), (3,1), (4,0) at splits 1/4, 1/2, 3/4, and a constant polynomial (1,2) at 1/3, 2/3. The first case produces four pieces, the second three. The first restricted polynomial evaluated at its right endpoint gives (29/32,45/32), which agrees exactly with the original evaluation at global 1/4. Every value of the constant case is (1,2). Adjacent piece endpoints match.

## Complete runnable minimal worksheet

Save as toy.json:

    {"schema":"athos.curvesplit.classroom.v1","cases":[{"id":"case-linear","points":[[0,0],[1,1],[2,2],[3,3]],"splits":["1/2"]}]}

Run:

    python -B workshop.py study toy.json

The first piece interval is ["0","1/2"] and coefficients [["0","0"],["1/2","1/2"],["1","1"],["3/2","3/2"]]. At local 1/2, global 1/4, both sample values are ["3/4","3/4"] and match is true. The second piece starts at ["3/2","3/2"] and ends at ["3","3"]. This exercise demonstrates exact local/global parameter identity without approximating the coefficients.

## Input schema and validation

Exactly schema and cases at root; schema athos.curvesplit.classroom.v1. Cases list 1–12 entries. Each case contains exactly id, points and splits. Unique id matches case- followed by a lowercase letter and up to 31 lowercase letters/digits/hyphens. Points is four coordinate pairs (two values each). Numeric values are integers or rational strings of the form -2, 0, 3/4; no binary floats or bools. Reduced absolute value <=20 and denominator <=100; rational string numerator maximum four digits and denominator maximum three, nonzero. Splits is a list of zero to five strictly increasing interior rational values, 0<t<1. Empty splits yields one identity interval [0,1]. Duplicate JSON keys, unsupported numbers, malformed points, repeated or endpoint splits reject. Use regular local UTF-8 JSON files, no symlinks, maximum 32 KiB (32,768 bytes).

## Architecture and mathematics

    exact source bytes -> strict abstract worksheet validation
      -> original exact de Casteljau subdivision on successive declared intervals
      -> each interval's four exact rational coefficient pairs
      -> five fixed local rational samples and corresponding global parameters
      -> independent direct original and restricted polynomial evaluations
      -> exact adjacency check, static printable table, JSON/CSV and deterministic ZIP

For an interval [a,b], the local value u corresponds to global a+(b-a)u. The original cubic is the Bernstein sum of its four coefficient pairs with weights (1-t)^3, 3t(1-t)^2, 3t^2(1-t), t^3. The original native subdivision's successive splits at local (b-a)/(1-a) give the exact coefficients on successive declared intervals. The workshop checks equality of the two direct rational evaluations at the fixed sample values 0, 1/4, 1/2, 3/4, 1, and exact adjacency by comparing final and initial coefficient pairs of consecutive pieces. The original subdivision identity is a polynomial identity; the explicit sample equality is a classroom witness, not an exhaustive enumeration of every real argument. The independent tests use the power-basis expansion, not the native blending recurrence.

## Output contract

Report JSON schema athos.curvesplit.report.v1; credit; source_sha256 (exact original bytes); cases in input order. Each case has id, original_coefficients (four ordered pairs of reduced rational strings), splits (canonical reduced fractions), pieces (ordered interval results), adjacent_endpoint_identity Boolean true after check. Each piece has index (one-based), interval (two rational strings), coefficients (four ordered exact rational pairs), samples (five entries in increasing local order). Each sample has local and global parameter strings, piece_value and original_value (two exact rational strings), and match true after equality check. Output rational values always reduced; integers display without denominator. No derivative, speed, motion, operational plan or optimizer result in the workshop interface.

Samples.csv columns case,piece,global_start,global_end,local_sample,global_sample,piece_x,piece_y,original_x,original_y,match. Import rational columns as text if spreadsheet software converts fractions into dates. Static HTML labels each case, original and piece coefficients and complete sample witness table. ZIP includes exact input.json, report.json, samples.csv and report.html plus SHA256SUMS of the four payloads.

## CLI, recovery and privacy

    workshop.py study SOURCE
    workshop.py export SOURCE ARCHIVE
    workshop.py verify SOURCE ARCHIVE

Study requires no archive argument; export and verify require one. Completed commands exit 0, malformed source, argument or archive mismatch exits 2 with no JSON. Export exclusively creates a new local file, never overwrites. Verify reconstructs the exact ZIP from source and compares bytes, never unpacks supplied archive. Source and all outputs are local; use invented abstract coefficients only. Keep exact source bytes, ZIP, source/workshop version and runtime/compression implementation in private backup. Editing whitespace alters source hash and exact replay. Byte-level ZIP replay is qualified with same runtime/compression implementation; a different implementation may produce equivalent files with different ZIP bytes. Embedded manifest checks exact payload hashes independently, not a signature.

## Tests and licensing

    python -B -m unittest -v test_workshop
    (cd native && python -B -m unittest -v)
    sha256sum -c SHA256SUMS
    python -B package.py NEW.zip

Four new tests with 1,080 independent rational power-basis comparisons across nine signed coefficient shapes, five partition patterns and eight alternate samples per piece, supplied exact examples, malformed rational/points/splits and exact CLI export/replay/overwrite/tamper controls. Six original native tests passed unchanged. Eight original native files and original archive are exact. MIT and canonical Synthicsoft attribution grant included; see PROVENANCE.md and NOTICE.
