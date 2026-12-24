# SwitchDraft Text Studio v0.3.0

**The Rivers Era · RE-ACCESS-001**  
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

SwitchDraft is an explicit two-switch keyboard drafting application. Text Studio extends its earlier arithmetic-expression editor to ordinary multiline plain text that a person can draft, navigate, select, replace, review and export without typing individual letters. It preserves the original v0.2.0 archive and its exact terms. The new work focuses on composing, correcting and retaining a single editable text document; SwitchReview's synthetic calibration and ReviewDesk's separate durable document-approval handoff remain distinct programmes.

## Start

Python 3.10 or newer, standard library only. Extract this package and use:

    python -B textdraft.py --output approved.txt

To reopen an existing local UTF-8 document as an unapproved draft:

    python -B textdraft.py --input examples/input.txt --checkpoint draft.json --output approved.txt

In the terminal, Enter on an empty line advances the menu; one Space followed by Enter selects. The current text, zero-based cursor, selection bounds, revision, uppercase setting, history and action are printed separately on standard error. The actual approved text alone goes to standard output. The program does not execute, evaluate, interpret or send that text.

In a modern offline browser, open textdraft.html. Focus the editor panel and press Enter to advance and Space to select. The two large visible buttons perform the same actions. Held keys are ignored; Tab leaves normally. A local file chooser and the trusted checkpoint digest can initialize the session without installing any service. The browser uses local files only, with no network request, account, telemetry, global shortcut capture or hardware access. The exact current text, selected substring and nearby cursor context are shown explicitly. The browser's manual file selection/download setup remains separate from the two-switch editing workflow.

## Editing workflow

- The first five groups select letters a–i, j–r, s–z, digits and common punctuation. Select a group and scan the desired character, or cancel. Uppercase next toggles the next alphabetic selection; spaces, newlines, and punctuation are deliberate actions. Existing Unicode text can be retained exactly; the scanning alphabet itself is deliberately bounded to the listed Latin letters and punctuation.
- Move opens a persistent navigation submenu: single code-point left/right, line start/end, line up/down while preserving the available column, and document start/end. Select Return to leave the submenu.
- Selection opens an anchor and editing menu. Move to the intended position, select Set anchor, return to Move, and navigate to the other endpoint. The normalized selection is visible even when moving backwards. Inserting a character replaces the selection; Delete selected removes it; Clear anchor clears selection without changing text.
- Delete backward removes a selected region or the single preceding code point. Undo and redo preserve text, cursor and anchor snapshots; new text edits clear redo.
- Review starts on Return to editing, not approval. The entire exact current text is visible, including newlines. Advance to Approve visible text and select deliberately. A cancelled/closed session or EOF produces no approved text. The output file is created atomically at a fresh path only after approval, without an appended newline or overwrite. Read-only browser output appears after approval; a separate Download button saves the exact UTF-8 bytes.

The terminal uses escaped JSON display so literal control sequences cannot act as terminal commands. The local input contract allows UTF-8 text with line feed and tab; unsupported control characters, Unicode directional overrides/isolates and unpaired surrogates are rejected. Cursor and selection count Unicode code points, not grapheme clusters or display columns. The document cap is 2,048 code points, with 64 combined undo/redo snapshots and one million edit revisions.

## Save and resume

Select Save draft from the main menu. With a fresh --checkpoint filename, the CLI writes the canonical private checkpoint and prints its SHA-256. In the browser, the same action downloads a canonical checkpoint and displays its digest. Keep this digest separately from the checkpoint. Save does not approve, send, or change the draft. Each terminal export/checkpoint destination must be fresh.

    python -B textdraft.py --resume draft.json --pin ACTUAL_CHECKPOINT_SHA256 --output approved.txt

The file and pin are checked before recovery. Wrong pins, malformed JSON, duplicate fields, noncanonical data, invalid cursor values, unsupported characters and excessive history are rejected. Recovery preserves the text, cursor, anchor, uppercase flag, history and revision, but always opens a fresh unapproved editor session. Pending UI selection and approval are never carried over. Browser and terminal checkpoint bytes use the same canonical ASCII JSON schema with exact escaped Unicode.

    python -B textdraft.py --verify approved.txt --pin ACTUAL_APPROVED_SHA256

This checks exact bytes and the input text contract. A digest is an integrity reference, not a signature, proof of identity, or secure storage. Local files may contain private text and should be kept within the user's trusted local workspace.

## Reproducible example

The fictional classroom note uses only the two-switch controls to select a word, replace it and deliberately approve a final document. Use a fresh output filename:

    python -B textdraft.py --input examples/input.txt --output classroom-approved.txt < examples/switches.txt

Compare the resulting bytes with examples/expected.txt and its exact SHA-256 in examples/expected.sha256. The input remains untouched.

## Qualification

    python -B -m unittest -v test_textdraft.py
    node browser_fixture.cjs

Nine native Python tests cover actual terminal invocation, multiline text and cursor movement, Unicode, selection replacement, undo/redo, approval, cancellation, wrong pin, immutable fresh output and checkpoint validation. A separately implemented JavaScript editor is compared against 14,400 two-switch events across 90 test cases, including exact canonical checkpoint parity. The actual browser scripts run in a Node DOM fixture covering focus, Tab, held keys, source loading, recovery, undo, deliberate approval and exact download bytes.

The optional real browser acceptance script uses Playwright and an installed Chromium executable. This environment's Chromium launcher could not locate its executable, so graphical real-browser acceptance was not completed. The CLI and browser script fixture results are distinguished. Real assistive switch hardware, neural sensing, clinical use and WCAG conformance are not claimed.

## File map

- textdraft.py: native offline drafting, selection, review, and exact file exports.
- textdraft.js, textdraft.html, textdraft-ui.js: independent browser state engine and accessible local controls.
- test_textdraft.py, engine_fixture.cjs, browser_fixture.cjs: reproducible independent state and native tests.
- native_browser_acceptance.cjs: optional real Chromium test.
- upstream/SwitchDraft-v0.2.0.zip: immutable exact prior release with its original source, MIT grant and attribution license.
- LICENSE-SYNTHICSOFT-ATTRIBUTION: complete canonical first-party attribution license.

Source-only accessibility research. No inference about a person, no biological signal capture, no code execution, and no automated submission to external services.
