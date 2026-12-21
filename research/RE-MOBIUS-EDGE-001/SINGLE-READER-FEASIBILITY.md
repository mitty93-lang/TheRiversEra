# Möbius Edge Storage: single-reader feasibility handoff

**RE-MOBIUS-EDGE-001 · Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC**

## Decision

Run a hand-indexed optical bench comparison before attempting magnetic recording, higher density, or a write-capable machine. The half-twist gives one continuous boundary. It does not give the reader phase, correct tracking, or extra printed cells. The question for the bench is whether one fixed reader can use both runs with reliable addresses after a restart.

## What already exists

- The edge traversal follows the standard quotient construction of a Möbius band. [Viro et al., *Elementary Topology*, §21′5](https://webhomes.maths.ed.ac.uk/~v1ranick/papers/viro.pdf).
- An endless tape with a half-twist is established recording practice in the technical literature. [US2869789A](https://patents.google.com/patent/US2869789A/en) describes a Möbius tape reader and its transport. [US3030041A](https://patents.google.com/patent/US3030041A/en) describes a half-track head that successively sees both portions after a half-twist. [US3495047A, Fig. 7](https://patents.google.com/patent/US3495047A/en) is a useful comparator for alternate multi-track head arrangements. These documents establish technical antecedents, not the status of any claim.
- Conventional [IBM LTO](https://www.ibm.com/docs/en/ts4500-tape-library?topic=media-lto-data-cartridge) reads and writes multiple tracks in a linear serpentine format. [Timing-based track following](https://research.ibm.com/publications/timing-based-track-following-servo-for-linear-tape-systems) is a separate engineering problem. Real Möbius ribbons also deform; [Starostin and van der Heijden](https://www.nature.com/articles/nmat1929) analyze crease formation in wide bands. A graph does not model those mechanical effects.

The specific experiment here compares edge-address recovery with a separately sensed phase cue, under matched media and sensing budgets. It does not claim the ribbon geometry, two-pass tape reading, or head arrangement as new.

## Matched optical coupons

Print each coupon from the same flexible stock with the same usable length, width, seam allowance, cell pitch, and two runs of 24 cells. Use the same data patterns, check bits, and fiducial area on both. Duplicate marks through both faces in the same registration on both coupons so visibility does not favor the twist. Keep the seam and a short identical guard interval out of the cell count. Label the coupons behind their fixtures so the scorer can review runs without being shown the condition.

Use three conditions:

1. **Untwisted, one fixed reader:** camera and light sit at one locally flat edge window. They do not move to the other edge during a trial.
2. **Half-twist, one fixed reader:** identical window, lens, illumination, exposure, and reader logic. Hand-index the ribbon rather than driving it. Route the twist away from the imaging window and record any stalls, reverse motion, buckling, intermittent flips, or loss of focus.
3. **Untwisted, two reachable lanes:** use the same sensor or an independently costed second channel to read both runs; record any reposition delays and hardware difference. This is a full-reach reference. Do not silently compare a single reader against two readers as if the costs were equal.

The first two are a matched head-budget comparison. The third checks whether increased reach is worth any added access time or alignment burden under an equal-capacity comparison. None compares storage density.

## Addressing and restart witness

Keep the payload separate from two address cues: a repeated longitudinal fiducial and a complementary edge-run marker. The marker must be visible in the acquisition window on both orientations. Decode the marker without reading or trusting the payload. An independently logged requested address plus a separate index observation tells the controller what it expects. Check the payload only after the position and witness match. On missing, unreadable, or contradictory evidence return a hold, with a reason field.

The bare ribbon contains no controller state, authenticated generation, or indication of the elapsed lap count. Repeating positions alone provide two possible addresses. A counter that resets on restart is not an independent witness. Test blind restarts at predetermined positions in each phase, seam interruptions, missing markers, forced phase inversions, and payload/marker mismatches. Record ground truth from a separate, operator-visible coupon code; do not let that code into the reader's input. Also record correlated failures in which both observations mislead the controller together. A model with a perfect expected-address source cannot demonstrate detection of that case.

## Replay and decision gates

```sh
node research/RE-MOBIUS-EDGE-001/verify-reader-reach.js
```

The [recorded replay](reader-reach-result.json) matches an explicit edge-and-position walk against the closed-form forward wait. In the 48-cell example, one fixed ordinary reader reaches 24 cells in at most 23 forward ticks. The half-twist reader reaches all 48 in at most 47 ticks. Means are 11.5 and 23.5 ticks over reachable targets, including a zero-tick hit. The opposite-edge counter includes positive half-twist and negative ordinary-loop comparisons. The two means cover different reachable sets. The counts are reach and ideal access costs, not measured speed. The model separately rejects missing or invalid cues and single-cue disagreement.

Before a write-capable test, require both orientations to resolve correctly after restart and no silent wrong-slot returns in a preregistered, balanced suite: use at least three separately made coupons of each type; cover both phases, all slots, and seam/low-contrast events; preserve all faults and holds in an append-only log. Report unique reachable slots, incorrect accepted slots, holds, median and 95th-percentile reacquisition ticks and elapsed times, and the observations per physical coupon. A wrong accepted slot is a stop condition. Zero failures in a clustered test is a result for those trials, not a field failure-rate guarantee. If reach demands uncontrolled camera motion or frequent manual re-alignment, stop and redesign rather than claiming a fixed-reader pass.

The current deliverable is an experiment design and software replay. The bench, wear, density, read speed, durability, and physical interrupted writes have not been measured. Downstream bank and selector behavior remains in [generation-aware restart](REPEATED-RESTART.md) and the [selector-copy checkpoint](SELECTOR-COPY-FAULTS.md).

[Project attribution license](LICENSE-SYNTHICSOFT-ATTRIBUTION).
