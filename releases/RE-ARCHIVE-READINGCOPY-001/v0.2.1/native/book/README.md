# BookIDReview v0.1.0

Find ISBN transcription mistakes and duplicate identifiers in a saved catalog list. BookIDReview validates ISBN-10 and ISBN-13 checksums, groups legacy ISBN-10 with its equivalent 978 ISBN-13, and reports one-based row numbers without echoing original values.

Run `python3 -I -B bookidreview.py EXAMPLE.json` with a JSON array of ISBN strings. Spaces and ordinary hyphens are ignored. Exit 0 means no findings, 1 returns review rows, and 2 rejects malformed input without a report. A valid checksum does not establish registration, ownership, edition identity or current availability. The tool does not fetch catalogs, generate new IDs, or alter input.

The [International ISBN Agency Users' Manual](https://www.isbn-international.org/content/isbn-users-manual/29) documents ISBN formats and checksum rules. Its example 978-0-11-000222-4 validates. Independent checks perturb each individual digit in that reference (117 variants) and separately verify cross-form de-duplication. ISBN checksum verification does not catch every possible multi-digit error.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
