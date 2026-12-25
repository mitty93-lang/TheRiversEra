# ExhibitBag Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. The Rivers Era, archival and publication education programme.

Create a real local BagIt-style archive of invented classroom exhibit texts, verify the exact payload and tag manifests, and recover the exact original lesson or one selected exhibit from a trusted digest. The original BagDocket inspects an existing BagIt ZIP; ExhibitBag authors a bounded complete archival package with exact original source retained for reproducible restoration. It is distinct from TextTable CSV, BookletForge EPUB and other reading artifacts. No real records, arbitrary files, external retrieval, scripts, upload, signing, or network access.

## Installation and complete workflow

Extract the source ZIP into a writable folder. Python 3.10+ standard library only. No internet or dependencies.

    python -B exhibitbag.py build EXAMPLE.json classroom.zip
    python -B exhibitbag.py verify classroom.zip ACTUAL_SHA256
    python -B exhibitbag.py restore-lesson classroom.zip ACTUAL_SHA256 recovered.json
    python -B exhibitbag.py export-exhibit classroom.zip ACTUAL_SHA256 exhibit-story story.txt

Use the SHA-256 printed by build. Keep the trusted digest separately from the archive. The included EXAMPLE-BAG.zip is an actual BagIt text package, SHA-256 d6805aae75624f777290577373c98194ebe6fb495f3f5ed2d435b7b3ff7bbf84. It contains exact original lesson JSON and three fictional exhibit texts, including Unicode, LF, CRLF and a literal tab, with exact bytes preserved. Recover the lesson into a fresh JSON file and compare with the original. Export one named exhibit to a fresh text file. No arbitrary ZIP paths are extracted. To revise, create a new lesson and fresh archive filename; earlier editions remain untouched.

## Author a fictional collection

    {"schema":"rivers.exhibitbag.lesson.v1","title":"Toy paper exhibits","exhibits":[{"id":"exhibit-leaf","text":"Invented paper leaf.\n"}]}

Save as toy.json and use build toy.json toy.zip. Root exactly schema,title,exhibits; schema rivers.exhibitbag.lesson.v1. Title trimmed nonblank 1–120 code points, one line with no control characters or tab. 1–16 exhibits, each exactly id,text. ID unique exhibit- followed by lowercase letter and up to 25 lowercase letters/digits/hyphens; no input paths. Exhibit text 1–3,000 code points, nonblank, literal UTF-8 text; CR/LF/tab preserved, other Unicode C category characters rejected. Input strict UTF-8 <=64 KiB. Duplicate fields, invalid IDs, malformed source and unknown fields rejected. Only invented plain-text classroom exhibits.

## Archive layout and native validation

The deterministic ZIP contains:
- bagit.txt: BagIt 1.0 declaration and UTF-8 tag encoding.
- data/lesson.json: exact original source bytes.
- data/exhibit-ID.txt: exact UTF-8 exhibit text (actual filename uses the complete validated exhibit- ID).
- manifest-sha256.txt: sorted SHA-256 manifest for every payload member, no extras.
- bag-info.txt: fictional collection title as External-Description and exact Payload-Oxum (payload byte count dot file count).
- tagmanifest-sha256.txt: sorted exact digests of bagit.txt, bag-info.txt and manifest-sha256.txt.

The original native BagDocket routine validates the generated packet in a disposable local directory, exact payload manifest and computed/declared oxum before successful build. The integrated independent test validates both manifest sets, every actual payload byte and oxum. No fetch tags or alternate payload. This is a bounded local text profile, not generic BagIt conformance, authenticity/signature or an arbitrary archive restoration utility.

## Verification and recovery

Verified operations require a supplied 64-character lowercase hexadecimal digest; read a regular local BagIt ZIP <=1 MiB, compare exact bytes to that pin, reject duplicate or unsupported candidate member inventory, read only the bounded specific lesson source (<=64 KiB), regenerate the entire deterministic archive, and require every byte to agree. No untrusted member is extracted to the filesystem. Even a changed archive with a newly supplied transport digest fails exact replay unless it is itself a valid newly authored archive; a digest does not establish identity. restore-lesson writes only exact embedded source after full replay, export-exhibit writes only the exact parsed text for a declared ID. Build/export requires fresh filename and expected .zip/.json/.txt suffix, exits 0 on success or 2 for invalid input/file/replay failure. No existing file overwritten. This creates and recovers fictional classroom material only; keep local backups and separate trusted pins.

## Qualification and source rights

    python -B -m unittest -v
    (cd upstream && python -B -m unittest -v)
    sha256sum -c SHA256SUMS
    python -OB package.py NEW.zip

Five integrated and three unchanged original tests. Independent 216 fictional three-exhibit combinations across plain text, Unicode, LF, CRLF and tabs, every payload byte, exact separate tag/payload manifest coverage and hashes, oxum and complete restore verified. Example, malformed inputs/title line injection, actual CLI build/verify/restore/export, no overwrite, repinned altered archive denial and optimized packaging mandatory-entry omission guard. Exact original BagDocket full source and original archive retained, original manifest and canonical published archive rebuilt exactly. No real records or external distribution.

See PROVENANCE.md, NOTICE, MIT LICENSE and canonical LICENSE-SYNTHICSOFT-ATTRIBUTION.
