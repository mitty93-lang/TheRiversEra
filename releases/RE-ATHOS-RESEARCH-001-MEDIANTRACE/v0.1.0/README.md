# ATHOS MedianTrace Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. The Rivers Era abstract numerical mathematics education.

## Purpose

Create a complete exact number-line classroom worksheet from invented weighted tiles. The original MedianInterval reports the set of weighted median points and minimum absolute-deviation sum. MedianTrace shows how that result arises: each positive-weight knot, exact loss at it, one-sided slopes, each intervening linear segment, tails and authored probe positions. A flat interval can contain multiple equally valid medians. No selection among medians or operational optimization is performed, no real group or measurements, and no physical data.

## Run

Extract the distribution to a writable local directory. Python 3.10+ standard library only, no account or network.

    python -B mediantrace.py build EXAMPLE.json lesson.zip
    python -B mediantrace.py verify EXAMPLE.json lesson.zip 0f6cf16c4e8bb00a590ce26226feb6d6724a745dc9c465444849411757795d49

For other lessons retain the digest output by build. Open worksheet.txt and report.json. The example has weights 1 at 0, 1 at 4 and 2 at 6; a weight-zero tile at 100 remains inert. The loss decreases with slope -2 between 0 and 4, is flat at 8 between 4 and 6, and increases with slope 4 beyond 6. The native minimum interval [4,6] includes all interior points. Probe 5 has loss8; probe 8 has loss16. The worksheet is exact rational arithmetic.

## Author a lesson

    {"schema":"athos.mediantrace.lesson.v1","title":"Invented tile lesson","tiles":[{"id":"left","value":"1/2","weight":1},{"id":"right","value":3,"weight":1}],"probes":[0,1,2,3,4]}

Save as lesson.json; build lesson.json result.zip. Root exactly schema/title/tiles/probes. Strict UTF-8 JSON up to 64 KiB, unique keys. Title 1–120 trimmed printable characters. 1–64 tiles, each exact id/value/weight, unique ID lowercase letter followed by lowercase letters/digits/hyphens max40. Value and weight bounded exact integers or quoted rational/decimal strings under original native format; floats, booleans, malformed or nonfinite values reject. Weight nonnegative, at least one positive. Repeated positions combine for knot effects; zero-weight tiles have no effect. 0–64 exact probe positions, given order retained. All input is invented abstract numbers.

## Method

For a symbolic number-line point m, loss is the sum over tiles of weight × absolute difference between tile value and m. The left slope at m equals weight strictly below minus weight equal or above; the right slope equals weight below or equal minus weight strictly above. Between adjacent positive knots, the function is linear. The report gives left/right endpoint losses and verifies slope against both one-sided values. The original weighted median interval gives no arbitrary tie choice; probes report their exact loss, excess over minimum and membership in the minimum interval. Outer-tail slopes are negative/positive total weight. No real-life decision, optimization or statistical inference.

## Packet and recovery

- lesson.json: exact input bytes.
- report.json: author credit, source SHA, native exact median result, positive knots and one-sided slopes, intervening intervals with exact losses and slope, outer-tail slopes, probe records with loss and excess and minimum membership.
- worksheet.txt: exact printable teaching trace.
- manifest.json: three payload hashes.

Build and verify share one 8 MiB packet limit. Build checks packet size before opening a destination; any unsupported result exceeding limit leaves no new file. Build requires absent .zip and exits0 with SHA. Verify replays from independently retained exact source and digest, comparing entire bytes; even altered/re-pinned output rejects. Malformed source, invalid weight, oversized result, occupied file or replay mismatch exit2. Keep trusted original source and verified packet together. Digest identifies bytes, not person/signature. Interrupted writes can leave incomplete new output; use fresh filename.

## Qualification and rights

    python -B -m unittest -v
    (cd upstream && python -B -m unittest -v)
    sha256sum -c SHA256SUMS
    python -OB package.py fresh.zip

Four integrated tests, including 702 independent symbolic weight/value cases and 5,616 probe checks using direct loss and finite difference references, actual CLI replay, altered/re-pinned packet and bounded output no-create. Three unchanged original tests include 250 direct-loss seeded datasets. The complete exact original archive/source is retained, including invented fixtures and original MIT/notice. Same-runtime deterministic package with fixed inventory and parent pins. See PROVENANCE.md and exact licenses. Pure abstract mathematical education.
