# RE-MOBIUS-EDGE-001 · Möbius-edge storage
## Engineering checkpoint 0.1
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

**Question.** Can a passive half-twist present two edge segments of the same strip to one stationary edge reader in one continuous path? The candidate is a strip joined after a half-twist. The control is an untwisted strip with the same circumference, number of edge sites and sampling resolution. This checkpoint reports a reproducible software result, not a hardware prototype.

### Acceptance condition
Let L be the positive integer number of discrete sites encountered along one longitudinal lap on one local edge phase. The control has two disconnected L-site boundary cycles. A Möbius strip has one boundary: the same local edge becomes its counterpart at the seam, so the discrete route covers two phases in 2L steps. Taking L as longitudinal length rather than site count in the ideal continuous strip, its single boundary length is 2L, compared with two components of length L in the control. Stretching, sensor offset, and the physical seam can alter measured travel distances.

Label a site by position p in [0,L) and phase f in {0,1}; logical slot is fL+p. Motion increments p on both designs. At the seam the twisted candidate toggles f, and the control retains it. Returning to p=0 after one lap does not identify a unique slot. Firmware must independently recover phase and a trusted expected slot before reporting a match; a phase-free, invalid, or interrupted observation is held, not guessed. A self-consistent but jointly incorrect observation and expected witness remains possible; independent reference acquisition and freshness belong to the physical test, not this verifier. No timing, payload-integrity, or endurance property follows from the topology.

### Reproduce the checkpoint
No dependencies or network. Use Node.js and run from repository root:

```sh
node research/RE-MOBIUS-EDGE-001/verify.js
```

Expected deterministic output: see [fixture.json](fixture.json). The verifier enumerates all L=1–160, both graph types, all start sites, literal position/phase transitions for more than two laps, and resumption negatives. It independently walks complete graph components to detect split/missing cycles. L=1 is a discrete seam edge case, not a physical geometry. **Measured software only:** 11,076,800 literal transition comparisons and 360,640 resumption checks. The comparator gives both designs exactly 2L logical cells. Any apparent benefit is routing one reader to the two local edge phases without an active edge switch, not doubling device capacity. A control equipped with an active switch or second head is a separate engineering comparison, not a failure of either topology.

### Experiment stages
1. Build matched twisted and untwisted strips with equal material, width, circumference, edge markings, seam fabrication, reader aperture, scan speed, and nominal sampling density. Blind ID labels to the analyst. Record geometry, reader tolerances, phase confidence, calibration and seam crossings.
2. First compare route coverage with the same stationary reader and no active switching. Score distinct expected sites read versus site visits, duplicates, missing sites, path length, and seam failures. Independently track phase and position with a reference instrument. Add separate switched-control and dual-reader runs to isolate costs and throughput.
3. Test clean starts, starts between landmarks, deliberate phase inversion, stopping at or across the seam, intermittent sensor observations and replayed/stale witnesses. Require explicit hold on ambiguous observations and no false accepted slot across the planned test set. Report false matches, refusal/hold rate, recovery latency, and raw traces without collapsing missing evidence into a pass.
4. Only after physical route validation, compare payload error rates, usable bits per unit length/area, read/write speed, tension and endurance at matched constraints. Prespecify repetitions, tolerances, failure reasons and criteria before data acquisition. Bare undecorated topology without extra fiducials is a stretch test: separately establish whether any available sensing method recovers phase at all.
5. Stop physical trials for seam deformation or reader instability; preserve raw traces and stage labels. Treat durability, reliability, payload capacity, commercial readiness, and a universal physical advantage as untested.

### Status and licensing
Physical construction, payload integrity and all hardware experiments are open. This narrow branch contains the public research specification and independently replayable test fixture only; no private files. License: [Synthicsoft attribution terms](LICENSE-SYNTHICSOFT-ATTRIBUTION), exact copy of the repository terms at base commit `d7a57afc4b5de0b8d712f78685fb1f7d9ce8149f`.
