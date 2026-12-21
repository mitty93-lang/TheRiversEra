# RE-MOBIUS-EDGE-001 · Generation-aware restart checkpoint 0.3
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

This software study extends [checkpoint 0.2](PAYLOAD-RESTART.md) from a fresh staging bank to repeated writing and stale selector observations. Same two banks, payload widths, graph slots, trusted address tests and operation ordering on twisted and untwisted models. No new hardware or topology-specific durability evidence.

## Contract
Each generation reuses the currently unselected bank. Invalidate and retag the staging record, write its payload, seal it, then model a single atomic publication of the selector and generation. A power cut only occurs between these persistent steps. Disallow integer wrap; no generation reuse across successful commits. This is a bounded sequential model with a single writer and one-bit payload, not a proposed physical atomic implementation.

Restart takes a fresh generation anchor independently of the observed selector, and still needs matching position and phase against the trusted slot. If a valid-looking selector's generation does not match the anchor, hold it. Its selected bank must also match the generation, be sealed, and contain a complete payload. An old selector and an equally stale anchor can agree and may recover an old bank that has not yet been overwritten. This checkpoint does not solve anchor establishment, independent freshness, atomic hardware publication, torn anchors/selectors, concurrent writes, or retention. Retagging is assumed persistent before writing. Retries start only after a cut in this test, not after ambiguous reads in a real device.

## Reproduce
```sh
node research/RE-MOBIUS-EDGE-001/verify-repeated-restart.js
```
Expected counts in [repeated-restart-fixture.json](repeated-restart-fixture.json). Exhaust lengths 1–20, both graph models, all slots and all 16 sequences of four one-bit values (initial payload plus three successive transactions). At each cut an oracle uses transaction/cut indices, not the tested selector or bank contents, to specify the expected generation and value. Replay historical selectors under the current anchor; mutate bank ID, omit anchor and invert phase as separate controls. Clone every precommit persistent cut state, rerun the intended transaction and check the exact newly committed payload.

Measured software: 201,600 cut states, 241,920 stale selector rejections and 161,280 fresh retry checks. Physical readback/restart, authentication, capacity and endurance remain untested. [License](LICENSE-SYNTHICSOFT-ATTRIBUTION).
