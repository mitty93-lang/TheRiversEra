# SwitchReview v0.1.0

Replay how a noisy switch signal becomes a text edit, without running code or writing a source file. SwitchDraft starts with a clean keyboard switch signal; SwitchReview adds synthetic calibration, a draft transaction, and recovery when the underlying document has changed. This is a synthetic experiment, not a clinical assessment or device interface.

    python -I -B switchreview.py EXAMPLE.json

Python 3.10+, no dependencies. Provide a local JSON document, selectable [start,end,replacement] patches, calibration [score, intended] labels, and events. Scan changes the option, a qualifying pulse creates a preview, edit_preview adjusts its replacement, and an explicit confirm with the current revision commits. A simulated external revision invalidates a preview, even if the user now confirms at the new current revision. Undo requires the exact committed revision and restores the old text, assigning a new revision; stale undo is refused. A pulse never confirms or executes text. Document coordinates count Python Unicode code points, not grapheme clusters or terminal columns.

The calibration minimizes 4× false accepts + false rejects over bounded integer thresholds, with conservative threshold chosen on exact ties. The fixed reference threshold is 50. In the shipped sequence the calibrated threshold is 65, and it filters the intentionally noisy pulse at 60: two previews rather than three, with the same one approved edit and one undo. Both reject two stale confirmations and end at revision 3 with original external edit preserved. The independent state oracle checks every four-event sequence over five event types. The published example and labels are original synthetic inputs, not biometric or human observations.

See [W3C WCAG 2.2, error prevention](https://www.w3.org/TR/WCAG22/#error-prevention-all) for the design principles behind reversibility and explicit confirmation. This prototype does not claim website conformance. All editing is in-memory. Inputs and previews are local, and the authored examples contain no real user data.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
