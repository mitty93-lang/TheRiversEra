# SwitchHoldout v0.1.0

Test a simulated switch classifier on independent synthetic signals before allowing a revision-bound text replay. SwitchReview calibrates from labeled examples and requires explicit approval to edit; this extension adds a separate, one-pass evaluation before replay. No device or biometric input and no execution of generated text.

    python -I -B switchholdout.py EXAMPLE.json

Input includes the documented SwitchReview replay, separately generated named evaluation scenarios with labeled noise and intended score lists, overall confidence, and maximum false-accept and minimum intended-accept rates. A replay runs only when every learned-threshold scenario meets the limits. Failed qualification produces a statistical report and null replay. A malformed score exits 2. Fixed threshold 50 is the comparator.

The threshold is chosen only from calibration, before viewing held-out scenarios. The W3C [error-prevention design principle](https://www.w3.org/TR/WCAG22/#error-prevention-all) motivates retaining confirmation and undo. Frozen thresholds use outward-rounded one-sided [Clopper–Pearson](https://doi.org/10.1093/biomet/26.4.404) bounds via the published PauliShot implementation. The tail budget divides the overall error by four times the number of scenarios: two directional metrics for each of two frozen thresholds. The union bound applies on shared samples. A valid confidence interpretation assumes i.i.d. samples within each held-out class, fixed scenarios, and no use of the holdout to choose thresholds, limits or scenario list. Original invented fixtures illustrate mechanics only, not real-world performance or conformance.

Both shipped synthetic sets each have 60 records per class. Both qualify at threshold 65; both fixed-threshold cases fail. The accepted replay requires a fresh preview and confirmation, rejects two stale approvals, and permits one undo. A separate failed evaluation is tested and leaves no replay. Included dependencies are unchanged prior releases: SwitchReview, PauliShot, and PauliInverse.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
