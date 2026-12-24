# SwitchDraft digit-mode two-switch interface
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
LicenseRef-NULLIFY-Attribution-1.0; earlier MIT grant retained for parent.

The original SwitchDraft interface edits each operand one unit at a time.
This alternative switch-only mode changes tens and ones separately.
Use Enter to scan and Space then Enter to select each digit or operator.
Cancel is a selectable option in each digit menu. Review initially
highlights return to editing; advance explicitly to approve the visible
text. Quitting, EOF or malformed input never emits approved text.

    python -B switch_digits.py

Status, scanning and review go to standard error; the approved canonical
arithmetic expression goes to standard output only. The expression is
never evaluated or executed; no devices are accessed.

    python -B -m unittest -v

13 tests passed, including all 30,000 combinations of supported operands
and operators via the switch menu state machine (maximum 56 deliberate
events from the initial state using the test traversal). The native CLI
produced 99 * 99 with fewer than the 198 unit-increment actions the
prior mode needs for operands alone. This is a keyboard-input prototype,
not a biological signal or assistive-device efficacy result.
