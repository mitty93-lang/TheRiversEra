# SwitchDraft v0.1.0

SwitchDraft lets a person draft a small Python arithmetic expression using two deliberate keyboard actions. It is a terminal prototype for accessibility research and practice. It listens only to input submitted in its own prompt. It does not collect biological signals, observe other applications, run the expression, or edit files. The only committed output is one approved line of plain text.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Quick start

Use Python 3.10 or later.

```sh
python switchcode.py
```

1. Press **Enter** on an empty line to move to the next labelled action. The menu wraps.
2. Type **one Space, then Enter** to activate the current action. To use a hardware switch, map its normal host keyboard output to the desired action. No device discovery or input capture is required.
3. The draft is visible after each action. Choose **preview text edit** to enter a bounded expression directly, or continue scanning to adjust its two operands and operator. Type `cancel` to return from editing or review.
4. Choose **review for approval**, inspect the draft, then press **Space followed by Enter** again to approve. Quitting, cancellation, or end of input produces no approved output.

Example output: `7 * 4`. The tool accepts only operands 0–99 and the operators `+`, `-`, and `*`. It never evaluates the expression. Status and preview go to standard error; approved output goes to standard output only. No file is written by the tool.

## Using the prototype

Scan advancement is manual and has no deadline. Menu labels and preview are plain text without colors, cursor tricks, or silent state changes. A keyboard user can progress exclusively with two actions; text editing and text cancellation remain optional. To leave review without typing, end input; nothing is emitted. A line-oriented terminal must deliver the mapped events as documented.

## Verification

`python -m unittest discover -v` exercises a switch-only session, editable drafts, separate approval, cancellation, bounds, malformed input, and a real CLI process. See TEST-RESULTS.md for the verified usage and what has not been tested.

License: MIT.
