# ArchiveCard Reading Copy Studio v0.2.1

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

The Rivers Era · RE-ARCHIVE-DATE-001 and RE-ARCHIVE-ISBN-001. A local workshop for an invented archival catalogue. Load a fictional batch of cards, let the original ArchiveWindow identify possible and guaranteed date bounds and the original BookIDReview check saved ISBN syntax/check digits and cross-form duplicate groups, inspect the resulting inventory, explicitly choose one disposition for every card, approve the exact preview and export a selected-only reading copy. Keep each edition and approved copy locally. Independent source replay verifies it without the workspace.

This product combines two actual archive metadata tracks into a complete review and handoff workflow. It is distinct from FolioLinks EPUB structural review, ChartTeller dated chart comparisons and ReadingGuide note authoring. It performs no real bibliographic lookup, rights determination, book acquisition, document scraping, identity matching, scheduling, real personal-data processing or external publication. Use invented card titles and labels only. Example ISBN digit strings are checksum examples from the existing public mathematical demonstrations, not claimed assignments to fictional books.

## Install and complete quickstart

Python 3.10 or later, standard library and SQLite only. Extract into a private writable folder. No packages, external network or account. On Windows substitute py -3 if needed.

    python -B studio.py init cards.sqlite
    python -B studio.py intake cards.sqlite 0 example.json
    python -B studio.py review cards.sqlite 1
    python -B studio.py preview cards.sqlite 1 example-decisions.json
    python -B studio.py approve cards.sqlite 1 example-decisions.json 4c2b609efcc2731c7bff1ce9322cb2da5239b1e67fb9c1ebc467e04ddbe624d0
    python -B studio.py export cards.sqlite 1 reading-copy.zip
    python -B studio.py verify example.json example-decisions.json 1 reading-copy.zip

The exact example card A's date interval 2024-02/2024-03 has guaranteed overlap with the declared 2024-02-29 to 2024-03-02 window; the second uncertain month is possibly overlapping. Their cross-form checksum-valid ISBNs group together, so explicitly select only one. Card C has invalid date and checksum; card D is outside the date window. The decisions include A, omit B, hold C and D. The reading copy contains title/bounds of A only, counts include=1, hold=2, omit=1, and fixed provenance hashes. No raw ISBNs or excluded card titles/IDs are in the selected-only structure. View reader.html in the extracted evidence ZIP. The checksums and exact source review pins do not verify that an identifier was assigned to any book.

## Inputs

Source is exact UTF-8 JSON, 128 KiB max, root exactly schema, collection, window and cards. Schema archivecard.source.v1. Collection and card IDs are opaque fictional- followed by a lowercase ASCII letter and up to 31 lowercase letters, digits or hyphens. Card IDs are unique and cannot equal collection ID. Window is exactly two inclusive ISO YYYY-MM-DD calendar dates, chronological, positive year. Cards list 1–48, each record exactly id,title,date,isbn. Title printable trimmed 1–100 characters; date printable trimmed 1–21; ISBN printable trimmed 1–40. No multiline or unexpected keys. Invalid date or ISBN contents within these bounded strings become review findings, rather than causing automatic correction. Native supported date forms are positive four-digit year, year-month, exact date, or closed interval of two such endpoints separated by slash. Unsupported date uncertainty syntax and invalid calendar dates are held as invalid date. Native ISBN format/check digit checks normalize spaces/hyphens, group ISBN-10 against equivalent 978 ISBN-13, and reject invalid format/checksum. Cross-form grouping does not establish that titles or editions actually refer to the same object.

A complete minimal source:

    {"schema":"archivecard.source.v1","collection":"fictional-toy","window":["2024-02-29","2024-03-02"],"cards":[{"id":"fictional-a","title":"Invented card","date":"2024-02/2024-03","isbn":"0-306-40615-2"}]}

Save as toy.json and intake in a fresh workspace. Inspect review SHA and source SHA. Create an independent decisions file:

    {"schema":"archivecard.decisions.v1","source_sha256":"COPY_ACTUAL_SOURCE_SHA","review_sha256":"COPY_ACTUAL_REVIEW_SHA","decisions":[{"id":"fictional-a","disposition":"include"}]}

Replace placeholders with actual exact digests. There must be one decision for every card, include/hold/omit only. No include when invalid date, invalid ISBN, or outside window, and at most one included member of any native duplicate group. Possible overlap can be explicitly included; it remains labeled possible, never promoted to guaranteed. The order of decisions does not determine output order. Source order is retained. Preview then pass its current exact receipt digest to approve. Approval attaches only to the latest unapproved revision.

## Architecture and output

    exact fictional source -> preserved native date and ISBN checks
      -> possible/guaranteed date-window relationships, bounds, issue inventory
      -> explicit per-card disposition and duplicate-group resolution
      -> preview + exact source/review/decision hashes and receipt
      -> persistent versioned SQLite approval -> selected reading copy
      -> JSON / static HTML / digest manifest -> exact source replay

Review JSON schema archivecard.review.v1 contains credit, collection, input window, source_sha256, cards and review_sha256. Each card has id, title, date_bounds (precision list, possible [lower,upper], guaranteed [lower,upper] or null; entire date_bounds null for invalid expression), window_overlap (guaranteed-overlap, possible-overlap, outside or invalid-date), isbn_status (checksum-valid, format or checksum), duplicate_card_ids (including own ID for duplicate member), and issues list. Date overlap compares inclusive calendar ranges. Guaranteed overlap means at least one day of the query lies in the original native guaranteed interval, possible overlap means there is a possible shared day but no shared guaranteed day. These are not actual event dates.

Selected reading copy schema archivecard.reading-copy.v1 includes credit, collection, window, source_sha256, review_sha256, decisions_sha256, counts for every disposition, included_cards in original order, receipt_sha256. Included card fields id/title/date_bounds/window_overlap/isbn_status. This omits raw ISBN values, original dates and held/omitted records, though chosen titles and bounds are intentional content. Source hash covers complete raw source; exact preview receipt hashes preview without receipt field. Export adds version to this selected structure and writes cards.json, reader.html and SHA256SUMS. Source and decisions are not bundled. HTML uses literal escaped content and no scripts. SHA manifest detects differences, not identity or actual external approval. Version supplied to independent replay identifies the selected edition; verification does not independently establish historical existence.

## Persistent workflow, CLI and recovery

    studio.py init DB
    studio.py intake DB EXPECTED SOURCE
    studio.py review DB VERSION
    studio.py preview DB VERSION DECISIONS
    studio.py approve DB VERSION DECISIONS RECEIPT
    studio.py export DB VERSION ZIP
    studio.py verify SOURCE DECISIONS VERSION ZIP

Init exclusively creates a private database, mode 0600 on POSIX. Intake requires EXPECTED previous edition count (0 first), max 128 editions, same collection, distinct exact source bytes; versions sequential. A deliberate new raw source edition may have unchanged semantic content because this is exact-byte provenance. Each edition stores source unchanged and one optional approval decision file. Approval is only latest unapproved edition and requires exact receipt from preview. Earlier approved editions remain exportable. Every operation validates ordered source/approval hashes, inventory count/digest, all original native review and approval replay and version sequence before action. It detects uncoordinated deletion or corruption; a complete database+seal replacement is not cryptographically authenticated. Keep exact source and decision files and hashes outside the DB in a private backup. Close processes before copying the DB, then restore to a separate path, never silently reset a seal. Historical editions with no approval cannot export. To correct a prior version, create a new distinct source and approve the new review. No outbound sharing.

Export refuses existing ZIP paths; verify reads regular nonsymlink file and reconstructs exact bytes independently from SOURCE, DECISIONS, VERSION. All success exits 0, invalid input or archive mismatch exits 2. A held card remains a valid review finding. Preserve exact raw inputs and same runtime/compression implementation for byte replay. Unselected material may reappear if deliberately repeated in selected title text; this is selected-field scope, not anonymity or a general-purpose redaction tool. Do not use actual records or personal information.

## Troubleshooting

Stale edition count: inspect latest known revision and re-intake only with intended source. Unknown date or ISBN: review issue labels and correct the invented fixture separately rather than auto-filling. Stale decision: update source/review digest from fresh review and decide again. Duplicate member conflict: choose at most one or hold both. Preview mismatch: inspect new preview before approval. Missing seal or edited history: preserve file and recover verified backup. Different archive bytes: preserve exact source/decisions and correct version. No source or output is uploaded.

## Tests and original rights

    python -B -m unittest -v test_studio
    (cd native/date && python -B -m unittest -v)
    (cd native/book && python -B -m unittest -v)
    sha256sum -c SHA256SUMS
    python -B package.py ../rebuild.zip

Seven integrated tests include all 81 explicit decision permutations (32 admissible), 30 independent literal date-window day checks against 899 interval realizations each, selected-only reading copy, exact persistent approval and historical release, corruption/deletion holds, actual end-to-end CLI export/replay and tamper/overwrite rejection and strict optimized-mode packaging: exact 39-member payload allowlist, canonical regular nonsymlink manifest, missing/extra/duplicate/path traversal/stale digest and symlink rejection, plus exclusion of unrelated local files. Four original ArchiveWindow and four original BookIDReview tests unchanged; source ZIPs and all 24 original files exact. MIT grants/notices for each original remain intact; canonical first-party attribution grant included. See PROVENANCE.md. No physical hardware, external data or real archive qualification.

## Maintenance release 0.2.1

Initialization now closes the SQLite connection after commit or rollback. The test fixtures use the same lifetime rules. The database schema, review format and embedded reference archives are unchanged. Run python -B -m unittest in this directory, then in native/date and native/book.
