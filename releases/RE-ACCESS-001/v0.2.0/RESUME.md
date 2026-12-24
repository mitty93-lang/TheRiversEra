# SwitchDraft explicit draft save and resume
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
LicenseRef-NULLIFY-Attribution-1.0; earlier MIT grant retained.

An operator can pause a switch-only drafting session without losing
the current unapproved expression or bounded undo/redo history.
Supply a new path, then select the save draft menu action:

    python -B switch_resume.py --save draft.json

The status display gives the exact checkpoint SHA-256. To resume:

    python -B switch_resume.py --resume draft.json --pin CHECKPOINT_SHA256

Resume always opens the editing menu, never a prior approval state.
The operator must review and deliberately approve again before
any expression appears on standard output. Checkpoint contents are
limited to the expression and bounded edit history. Existing files
are never overwritten. No auto-save, network or expression execution.

    python -B -m unittest -v

18 tests passed. Native CLI saved an unapproved expression and history,
terminated without output, resumed with the trusted digest, restored the
redo branch and emitted 98 + 0 only after explicit approval. Wrong
digest, EOF after restart and existing checkpoint destination tested.
Keyboard workflow only, no biological-signal or medical efficacy claim.
