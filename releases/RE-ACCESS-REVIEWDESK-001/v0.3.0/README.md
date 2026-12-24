# ReviewDesk Studio Handoff v0.3.0

**The Rivers Era · RE-ACCESS-REVIEWDESK-001**  
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

A complete offline sender-to-recipient document handoff extension to ReviewDesk Studio. It transports deliberately selected current document revisions as one immutable, checkable text package, and opens the recipient's own editable workspace from the verified snapshots. It retains the original local editing and two-switch approval workflow without executing a draft, exposing pending text, sending files, or collecting human signals.

## Why it exists

The human interfaces and thought-to-code programme in the canonical Rivers Era research roadmap asks how to convert intentional input into an editable proposal without turning uncertain signals into executed commands. ReviewDesk Studio v0.2 established durable individual document review. This version enables multiple reviewed documents to move together through a deliberate handoff to a new local workspace. Each recipient can compare incoming text to an existing project or create an independent workspace and continue revision work with the original Studio.

The package preserves author-entered text and source revision numbers; it does not authenticate identities, establish a history of source approvals, or certify accessibility, clinical suitability, or switch hardware.

## Install and run

Python 3.10+ and the standard library only. Unpack the ZIP. Use an ordinary terminal and a local filesystem supporting SQLite locking and exclusive hard links. All commands run offline from the unpacked directory.

The original Studio is retained under `upstream/` with its own README and tests.

```sh
python -B upstream/studio.py sender init
python -B upstream/studio.py sender create letter upstream/before.txt
python -B upstream/studio.py sender create notes upstream/before.txt
python -B upstream/studio.py sender stage letter edit1 upstream/candidate.txt 0
python -B upstream/studio.py sender preview letter edit1
```

Copy the displayed confirmation digest. Approve only after reviewing the exact diff:

```sh
python -B upstream/studio.py sender approve letter edit1 0 CONFIRMATION_FROM_PREVIEW
python -B handoff.py preview sender letter notes
```

The handoff preview shows each selected name, current revision, exact text (safely JSON-escaped), UTF-8 byte size, SHA-256 and content binding. Results go to stdout; attribution/prompt messages go to stderr. A receiver does not need access to the sender's database or source files.

```sh
python -B handoff.py create sender reviewed.zip HANDOFF_CONFIRMATION_FROM_PREVIEW letter notes
python -B handoff.py verify reviewed.zip
python -B handoff.py restore reviewed.zip recipient PACKAGE_SHA256_FROM_VERIFY
python -B upstream/studio.py recipient list
python -B upstream/studio.py recipient read letter
python -B handoff.py compare recipient reviewed.zip
```

Alternatively, `python -B handoff.py guided sender reviewed.zip letter notes` displays the same exact package preview and prompts with Cancel selected first. Enter advances the selector, Space then Enter selects. A cancel, EOF or invalid input never creates a package. This is an ordinary terminal two-switch baseline, not a certified accessibility interface.

Use a new output file and new recipient workspace. The application does not overwrite existing exports or workspaces. The guided and explicit forms are alternatives, not sequential steps.

## Recipient use

`verify` validates the exact package member names, type, sizes, manifest fields, digest of each original UTF-8 text, and archive digest without extracting any supplied path. The package contains only selected current text and a manifest, not drafts, SQLite files, absolute source paths or whole histories. An independently crafted internally consistent ZIP is possible; the digest is an integrity check, not a signature, and should be compared using a separately trusted source when authenticity matters.

`compare WORKSPACE ARCHIVE` reports each incoming document as identical, different or missing based on exact UTF-8 bytes. It associates names case-insensitively on comparison and reports both source and local revisions; distinct source histories can produce identical text. This is read-only and never merges or applies an incoming change.

`restore ARCHIVE NEW_WORKSPACE EXPECTED_PACKAGE_SHA256` reopens the original Studio format at local revision zero per document; it records original sender revision and hashes in HANDOFF-ORIGIN.json, and publishes the new workspace marker last. It does not invent provenance or transplant approvals. The recipient may subsequently stage, preview, approve and undo new local edits with the unchanged Studio. Incoming text never executes. Any package transfer or identity verification remains a separate deliberate user action.

## Architecture and limits

- Exact original Studio → ReviewDesk → SwitchJournal stores ordinary local text and explicit per-document changes.
- Handoff acquires an immediate lock on each selected SQLite document in sorted name order, then keeps all locks while reading the set. A busy database refuses the operation rather than emitting a partial package. Capture is exact at that lock-held point; subsequent edits are separate future versions.
- Canonical manifest ties the selected name, revision, SHA-256 and byte count to one confirmation. Reordering the same selection produces the same ZIP. Changed revisions (even after an undo to identical text), changed text, or changed selection require a fresh preview.
- A deterministic archive contains only MANIFEST.json and the explicitly selected documents. New outputs use a completed temporary file and exclusive final link.
- Recipient validation rejects duplicate case-folded names, arbitrary archive paths, encrypted entries, non-regular ZIP entries, excessive sizes, invalid revision/type, duplicate JSON keys, and mismatching members or hashes.
- Up to 32 documents, 4,096 Unicode code points and 16 KiB of UTF-8 bytes per document, 2 MiB compressed package limit. Names are bounded ASCII identifiers. The local account and filesystem remain the trust boundary; no shared-adversarial-filesystem or authenticated chain-of-custody claim.
- A pending proposal is omitted. A source revision number does not prove prior human approval; the current text may have been imported initially. No clipboard, microphone, camera, medical or neural data, network transport, or automation of external actions.
- The application does not claim conformance with a named assistive standard. See WCAG 2.2 error prevention as design background: https://www.w3.org/TR/WCAG22/#error-prevention-all .

## Native acceptance

Run:

```sh
python -B -m unittest -v test_handoff
cd upstream
python -B -m unittest -v test_studio test_reviewdesk
cd ..
python demo.py
python package_release.py ../rebuild.zip
sha256sum -c SHA256SUMS
```

The new native suite creates and edits documents with the real original Studio CLI, invokes the actual Handoff CLI as independent processes, and reopens the restored workspace with Studio. Checks include Unicode, revision-bound package approval and undo, expired previews, selection substitution, deterministic bytes, pending text exclusion, explicit two-switch cancellation/confirmation, wrong archive digest, no overwrite, bounded malformed input, busy-database refusal, and fault rollback. The three-state compare model is independently exhaustively checked over 81 four-document combinations.

All examples are original fictional classroom text, and no human participant or hardware result is claimed.

## License and provenance

See PROVENANCE.md and the exact upstream source manifest. New first-party material uses LicenseRef-NULLIFY-Attribution-1.0. The original MIT grant and custom attribution notice are retained under upstream. The older project and released artifacts are unchanged. See LICENSE-SYNTHICSOFT-ATTRIBUTION.
