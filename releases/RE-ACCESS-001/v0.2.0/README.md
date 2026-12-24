# SwitchDraft v0.2.0 — RE-ACCESS-001
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | The Rivers Era

SwitchDraft is an offline two-switch arithmetic text editor. Each selection can be made with only two deliberate keyboard actions. The user creates a small arithmetic expression, edits digits and operators, undoes or redoes changes, saves an unapproved draft, resumes it with a trusted digest, and separately approves text for output. A completed text file can be independently verified against the printed SHA-256. The application never executes or evaluates the expression; no biological signals, global input hooks, device discovery, external services or telemetry are involved.

## Quickstart

Python 3.10 or newer. Extract the package and run:

```sh
python -B switchdraft.py --save draft.json --output approved.txt
```

Enter on an empty line advances the highlighted menu choice. One Space followed by Enter selects the choice. Choose left/right tens and ones to enter digits, operator to select +, - or *, undo/redo to correct edits, then review. Review starts with return to editing; advance to approve visible text, then select. The selected text is printed on stdout and exported to a new approved.txt only after deliberate approval. Status and the export SHA-256 go to stderr. Quit or EOF produces no approved result.

Choose save draft for an unapproved checkpoint. The tool prints its SHA-256. To pick up the saved session:

```sh
python -B switchdraft.py --resume draft.json --pin DRAFT_DIGEST --output approved.txt
python -B switchdraft.py --verify approved.txt --pin APPROVED_TEXT_DIGEST
```

Use the real printed digests, and a fresh output path. Restarting always requires new approval. Output cannot overwrite a previous file or share the draft destination. A successful export of the example is the text 98 + 0 followed by a newline, not its numerical answer. The verifier checks exact bytes and the bounded expression grammar, not identity or a digital signature. If no --output is supplied, the original stdout-only workflow is preserved.

## Included native workflows

The original switchcode.py supports direct bounded expression editing and scanning. switch_digits.py provides efficient selection of tens/ones and an operator; switch_history.py supplies bounded undo/redo; switch_resume.py supplies explicit digest-bound checkpoints. switchdraft.py combines those native functions with approved-only text export and reread.

The original experimental switchdraft.html is retained as an optional in-memory interface. Its embedded JavaScript has been executed in a synthetic DOM fixture against independent Python state across 5,144 events. Native graphical browser acceptance remains unqualified because the installed Chromium binary could not start. The validated release workflow is the terminal editor. See BROWSER.md and optional native_browser_acceptance.py for the separate graphical test with supported Chromium and Playwright; it is not part of the standard-library terminal runtime or evidence of real assistive-device qualification.

## Verification

```sh
python -B -m unittest discover -v
```

The test suite uses Python and Node.js for the optional browser script fixture; Python-only use does not require Node.js. Includes exact exhaustive digit selection, history, save/resume, cancellation, wrong digests, approved export and no-overwrite native CLI tests. Package contains the original implementation and tests, the prior exact MIT grant plus new first-party attribution license. Source-only; no hardware or clinical qualification.

