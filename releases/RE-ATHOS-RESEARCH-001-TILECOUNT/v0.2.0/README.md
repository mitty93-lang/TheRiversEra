# ATHOS TileCount Domino Puzzle Workshop v0.2.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

The Rivers Era · RE-ATHOS-RESEARCH-001. A local educational puzzle laboratory: count all abstract domino coverings of a small blocked rectangular grid, condition that count on fixed dominoes, investigate the exact fraction of valid coverings containing any remaining possible placement, and inspect one complete witness. The original TileCount counts completions using exact integer row-profile recursion. The workshop retains it unmodified and uses its counts to construct a common placement worksheet. It is distinct from polygon geometry, abstract intervals, subset indexing and numeric root-finding. It is a paper-style classroom puzzle only; no physical placement, material design, route optimization or systems control.

## Installation and quickstart

Python 3.10 or later with standard library; no packages, accounts or network. Extract source ZIP in a private writable folder. Use py -3 instead of python on Windows if necessary.

    python -B workshop.py study example.json
    python -B workshop.py export example.json lesson.zip
    python -B workshop.py verify example.json lesson.zip

The first command prints complete JSON. Export creates a new evidence ZIP. Verify reconstructs it directly from the original input and compares exact bytes. Open the static local report.html after extraction. placements.csv provides a tidy table, report.json retains structured exact counts, input.json preserves the actual source, and SHA256SUMS checks every other member.

## A complete live example

Save toy.json:

    {"cases":[{"id":"case-square","board":["..",".."],"fixed":[]},
              {"id":"case-fixed","board":["...","..."],
               "fixed":[[[0,0],[1,0]]]}]}

Run python -B workshop.py study toy.json.

The 2×2 square has exactly two domino coverings. All four possible domino placements occur in exactly one covering, probability 1/2 in the uniform set of complete coverings. The 2×3 rectangle has three complete coverings; fixing the first column's vertical domino leaves two, a fraction 2/3. The witness is one valid complete arrangement, not a random draw or the only valid arrangement. The supplied fixture additionally demonstrates a blocked impossible two-cell board and a completely blocked board. There are zero completions in the first; the fully blocked board has one empty completion and an empty witness.

## Input and architecture

Strict UTF-8 JSON, up to 64 KiB; root exactly cases with 1–12 cases. Case exactly id, board, fixed. Unique case IDs match case- then lowercase alphanumeric initial suffix and up to 39 lowercase alphanumeric/underscore/hyphen characters. Board is a rectangular list of text rows, . open and # blocked. The wrapper's shorter side is 1–6 and longer side 1–8, at most 48 cells, tighter than the original native 8×64 count-only scope. fixed is a list of at most 24 dominoes; each domino has two exact integer coordinate pairs [row,column], zero-based in original entered orientation. Coordinates must be in bounds, both open, orthogonally adjacent, distinct, and disjoint from other fixed dominoes. Booleans, missing/extra fields, duplicate JSON keys, unknown board characters, repeated IDs and malformed grids reject. Empty fixed list means no conditioning. Fixed placements may be valid geometrically yet make the residual board impossible.

    exact source bytes -> strict UTF-8 / shape / board validation
      -> original TileCount count of full board
      -> mask fixed domino cells -> original count of residual board
      -> for every adjacent residual pair, mask that pair and recount
      -> exact marginal probability and cell partition consistency
      -> construct deterministic witness through verified positive residual counts
      -> JSON / CSV / static HTML -> deterministic evidence ZIP -> exact replay

Each fixed domino consumes exactly its declared two cells. There is a one-to-one correspondence between completions containing that domino and completions of the remaining masked puzzle. The exact placement count for a residual adjacent pair is the number of completions after also masking that pair. Divide by the total conditional count to obtain a reduced fraction, only when the denominator is positive. For each remaining open cell, its incident placement counts sum to the conditional total because each complete covering uses exactly one incident domino at that cell. The application validates that identity. The witness tracks the lexicographically earliest uncovered cell and first neighboring pair with a positive residual count until the original open cells are covered exactly once. It does not enumerate all coverings for larger admitted boards or claim a uniform random sample.

## Output contract

Report schema athos.tilecount-workshop.v1; credit, source_sha256 and ordered cases. A case includes id, original board, open_cells integer, canonical fixed pairs sorted by endpoint and pair, original_count and conditional_count decimal integer strings, fraction_satisfying_fixed reduced fraction or null when original_count is zero, residual_board with fixed cells shown blocked, remaining_placements list, cell_partition_identity Boolean true, witness null for no completion or list of coordinate pairs for one complete covering (including fixed placements). Empty witness is meaningful for an all-blocked puzzle. Every placement row has cells (two coordinate pairs), orientation horizontal/vertical, count as decimal string, probability as rational string or null, and classification: no-completions when conditional total zero, impossible if its count zero and total positive, forced if its count equals positive total, otherwise optional. Fixed placements are excluded from residual marginal rows and included in witness. Coordinates never silently transpose; native count may internally transpose a board but public output retains original orientation.

CSV headers case,row1,column1,row2,column2,orientation,count,probability,classification; blank probability means undefined. Import count and rational columns as text if spreadsheet software converts them. The generated HTML is static, labels each original grid and counts, lists the witness and complete marginal table. It does not execute embedded user input or require remote resources. JSON is authoritative for witness and fractional structure. Source checksums do not establish authorship.

## CLI, recovery and offline privacy

    workshop.py study SOURCE
    workshop.py export SOURCE ARCHIVE
    workshop.py verify SOURCE ARCHIVE

SOURCE must be a regular local file (not symlink). Study does not accept an archive; export and verify require it. Existing output paths are held rather than overwritten. Verify rejects missing, changed, symlink or non-identical ZIP by reconstructing known files from source, not unpacking arbitrary archives. All success exits 0; invalid input, argument error, archive mismatch or filesystem problem exits 2. A zero-completion puzzle is a valid mathematical result, not a command failure. If source is malformed, repair the invented classroom JSON and save a new file. If a fixed placement overlaps, inspect coordinates and remove the duplicated cell rather than interpreting the error as a zero count. Keep exact source, evidence ZIP and version in a private folder; no database, account or data transmission. Exact compression-byte replay is qualified for the included implementation and compatible runtime. Use invented grids only, with no actual personal or operational data.

## Qualification, packaging and rights

    python -B -m unittest -v test_workshop
    (cd native && python -B -m unittest -v)
    sha256sum -c SHA256SUMS
    python -B package.py ../rebuild.zip

Four integrated tests cover example counts, 2,048 independently enumerated 3×3 blocked-board and single fixed-placement situations checked against recursively enumerated complete sets including all residual edge counts, exact fractional probabilities and witness membership; invalid input and strict UTF-8; actual CLI export/verify, manifest and tampered archive rejection. Six original native tests remain unchanged, including all 512 blocked 3×3 boards and a known 8×8 count. Package uses a pinned exact manifest and deterministic ordering/timestamps. Original eight files and original public ZIP are included byte-for-byte with MIT license and notices. The complete first-party custom attribution grant is also included.

Original source https://github.com/mitty93-lang/TheRiversEra/blob/311259f83c93d3a4d231bbc05e1c6b27483be5a5/releases/RE-ATHOS-RESEARCH-001/v0.1.0/tilecount.zip ; SHA-256 18f8b067136ae970aed190ad572c648856a35a0e573406a798bf48857afb8292. New first-party material and original attribution: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
