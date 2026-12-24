# ReviewDesk Studio v0.2.0

**Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC — The Rivers Era**

A local, multi-document text revision application with durable per-document SQLite journals, explicit previews, revision-bound approvals, reversible edits, and export of an exact chosen snapshot. Documents are plain UTF-8 text and are never executed. A separate guided two-switch mode lets a reviewer select a document and pending edit, inspect the escaped diff, cancel or deliberately approve. No device integration, biometric sensing, network, clinical or assistive-device qualification.

## Start with the supplied classroom letter

Python 3.10+ standard library. Extract the ZIP to a directory; run the commands there. The studio directory must be new.

```
python studio.py my-studio init
python studio.py my-studio create letter before.txt
python studio.py my-studio create notes before.txt
python studio.py my-studio stage letter edit1 candidate.txt 0
python studio.py my-studio list
python studio.py my-studio guided
python studio.py my-studio read letter
python studio.py my-studio history letter
```

The guided interface displays a selected menu option. Enter on an empty line advances cyclically; Space then Enter selects. Cancel is selected first at each decision. Choose letter, then edit1, inspect the full preview, and explicitly select approval. The committed revision becomes 1. An EOF or cancel does not commit. The JSON result is stdout; prompts and previews are stderr. The interface uses ordinary terminal input and is not screen-reader/hardware certified.

## Explicit commands

```
python studio.py my-studio preview letter edit1
python studio.py my-studio approve letter edit1 0 CONFIRMATION_FROM_PREVIEW
python studio.py my-studio read letter
python studio.py my-studio export letter 1 SHA256_FROM_READ
python studio.py my-studio undo letter edit1 1
```

Use either guided OR explicit approval, not both. An approval applies only to the selected document, proposal, revision, original text and candidate. A stale or mismatched approval is rejected. The proof is a local content-binding digest, not authentication. Reopening a process does not silently apply pending edits. Undo restores prior content as a new revision. A snapshot export requires exact revision and the SHA-256 displayed by read; the approved/current text is exported to a fresh workspace exports/name-rN.txt. An imported initial document may also be deliberately exported. Pending candidate text never becomes the current snapshot without approval. Existing exports cannot be overwritten, and undo cannot change old exports.

## Data and rights

One workspace has documents/ (local SQLite journals) and exports/ (explicit snapshots). Restrict workspace access to the local user; no shared or hostile filesystem security claim. UTF-8 imports are limited to 4,096 characters and 16 KiB; filenames/IDs use simple bounded names. Input source files are not overwritten. Keep the journal private and back up a closed workspace as a unit. JSON and escaped diff previews do not inject terminal controls. All examples are author-created fictional classroom text.

Original ReviewDesk v0.1.0 and SwitchJournal native code are unchanged. The prior exact release archive and native tests remain included; this product extends RE-ACCESS-REVIEWDESK-001 through durable multi-document workspace management, document-specific approvals, guided scanning and explicit snapshot export rather than a synthetic one-off arithmetic replay.

Run `python -B -m unittest discover -v` and `sha256sum -c SHA256SUMS`. Rebuild with `python package.py ../reproduced.zip`. Prior MIT grant and notice retained; new first-party additions LicenseRef-NULLIFY-Attribution-1.0. See LICENSE-SYNTHICSOFT-ATTRIBUTION.
