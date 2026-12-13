# SwitchDraft v0.1.0 usability evidence

Verified with Python 3.12 in a command-line environment:

- A keyboard-only sequence using empty lines to advance and space-plus-Enter to select produced exactly `1 - 1` after a separate review approval.
- An editable draft accepted `7*4`, showed canonical preview `7 * 4`, and emitted that text only on approval.
- Closing input while reviewing and returning to scan without approval both left stdout empty.
- Separate subprocess validation confirmed the application entry point, stdout and attribution stream.
- Malformed expressions, arithmetic operators outside the documented set, injection-like strings and oversized input could not become approved output.

These are software interaction tests. No physical accessibility switch or screen reader was tested.
