# ChronoProof v0.1.0

ChronoProof reconstructs elapsed time across leap seconds in historical UTC timestamp archives. Data stewards, astronomy students and metrology analysts can feed it a text list of UTC labels and see their TAI timestamps and consecutive elapsed nanoseconds. A sequence that spans a leap second stays one second longer than ordinary calendar subtraction.

```sh
python -B chronoproof.py leap-seconds.list --file labels.txt
python -B -m unittest -v
```

Use Python 3.10+ offline. Supply timestamps via `--utc` or a text file with one per line. The format is `YYYY-MM-DDTHH:MM:SS[.fffffffff]Z`. The utility accepts documented positive leap labels, rejects invented leaps and unsupported timestamp ranges, and uses exact integer arithmetic. Absolute and elapsed nanoseconds are decimal strings in JSON to retain precision across readers. The 1900 TAI origin is a proleptic calendar coordinate, not a claim about a historical clock. Covered UTC dates run from 1972-01-01 until the table expiry, exclusively. For later records obtain a fresh NIST table. This is an archive converter, not a live timing service.

**Verification.** The package includes the original 10,741-byte [NIST machine-readable table](https://tf.nist.gov/leap-seconds.list) and validates the embedded SHA-1 checksum as a corruption check. Download SHA-256 is `cbff687cd829a25152838e5d7006ebe04640e4303f1c5645a8092d1b94c3c8dc`. The test compares all 28 effective calendar dates and offsets against the separately published [IERS Leap Second table](https://hpiers.obspm.fr/iers/bul/bulc/Leap_Second.dat) using its independent MJD epoch. IERS source SHA-256: `6cb6f5d4b819f2e568e25db4b0b26d89dedf031fdffb18bc94d40f4e94e268d7`. The included IERS CSV is a projection of date/offset facts with whitespace replaced by commas. NIST and IERS tables document the same timing standard, not independent observations.

The December 2016 benchmark returns consecutive TAI labels 00:00:35, 00:00:36 and 00:00:37 with one second between them. A fourth row one nanosecond later verifies that precision survives JSON output. See [NIST leap-second guidance](https://www.nist.gov/pml/time-and-frequency-division/time-services/leap-second-and-ut1-utc-information).

Software created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
