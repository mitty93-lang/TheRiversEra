# RE-MOBIUS-EDGE-001 · Payload restart checkpoint 0.2
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

This update tests an abstract power-cut model, extending the [addressing checkpoint](README.md). Both routes have the same slot count, payload types, old/staging banks, commit witness, operation ordering and reader policy. The seam changes reachability; it does not supply persistence, capacity, validation, or a reliable write primitive.

## State and event contract
One conceptual slot has an initialized old bank and fresh unsealed staging bank. Write one payload unit at a time to staging, seal only after every unit persists, then atomically flip a trusted persistent witness to the new bank. Interruption is modeled **between** atomic steps. The reader requires an independently trusted expected slot, usable position and phase, a bank-select witness, and a sealed, complete selected bank. A missing witness produces an explicit hold; there is no heuristic scan or guessed fallback. Premature publication of an unsealed staging bank produces a hold, never partial data. It is not guaranteed to recover the old payload if the witness is lost.

The independently specified cut oracle accepts the old payload at every cut strictly before the final witness step and the complete new payload immediately after it. It does not depend on the tested reader or its bank mapping. For both graphs the verifier exhausts lengths 1 to 24, every slot, all pairs of old and new bit strings of length 1 to 4, and every interruption boundary. Negative observations include wrong phase, missing phase, interrupted position, erased bank witness and artificially early witness publication. Graph-level orientation checks stay separate from the payload gate.

## Reproduce
```sh
node research/RE-MOBIUS-EDGE-001/verify-power-cut.js
```

Exact result: [power-cut-fixture.json](power-cut-fixture.json). Tested 2,726,400 modeled interruption states and 12,816,000 negative controls using the same observer contract for both graphs. This model assumes ordered atomic effects, a fresh staging bank, and a trustworthy slot/witness. It does not test torn marker or witness writes, repeated transactions, arbitrary corruption, physical interrupted writes, independent sensor acquisition or storage durability. Next test: fault injection on an explicitly calibrated matched apparatus; first record raw timing, write order, torn-state readback, and witness retention separately for both media.

[License](LICENSE-SYNTHICSOFT-ATTRIBUTION). Original source and licensing preserved from commit `d8cca1edebc3bb22d3fa5988078a3fed09336ffd`.
