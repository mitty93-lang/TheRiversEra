# NFCInventory v0.1.0

Find record names that look identical after Unicode canonical composition but use different byte sequences. NFCInventory reads a saved JSON list of labels and returns canonical collision groups, exact duplicates, original line positions and the Unicode database version. It treats labels as text only: no paths are opened, renamed or merged, and the tool does not predict filesystem-specific name rules.

Python 3.10+: `python -B nfcinventory.py inventory.json`. Use `--conformance` with a saved official Unicode normalization test file to evaluate its NFC vector relationships. It does not perform compatibility folding, case folding or spoof detection.

The actual complete [Unicode 15.0.0 normalization input](https://www.unicode.org/Public/15.0.0/ucd/NormalizationTest.txt) ran on the matching Python Unicode database: 19,074 data rows, zero NFC vector mismatches, source SHA-256 `fb9ac8cc154a80cad6caac9897af55a4e75176af6f4e2bb6edc2bf8b1d57f326`. The release includes 15 selected code-point records with source notice, not the full file. Node independently produced the exact NFC values for a local demonstration inventory. That inventory is an authored example, not an external file inventory. [Unicode UAX #15](https://www.unicode.org/reports/tr15/) supplies the conformance definitions; see [Unicode terms of use](https://www.unicode.org/terms_of_use.html) for included Unicode data, © 2022 Unicode, Inc.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for software.
