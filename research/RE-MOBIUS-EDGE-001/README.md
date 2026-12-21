# Möbius Edge Storage

**Research track RE-MOBIUS-EDGE-001 · Complete project package 0.5**  
**Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC**

[Complete project ZIP](Mobius-Edge-Storage-Project-0.5.zip) · [Package guide](PACKAGE.md) · [ZIP checksum](PROJECT-RELEASE-SHA256.txt)

**Can one reader reach both edge runs of a storage ribbon without switching tracks?** In our model, a half-twist joins both edge runs into one continuous route. The reader passes the same longitudinal position twice, once in each local orientation. The project tests whether those two observations can identify different storage locations reliably.

**Start here:** [run the tests](#run-the-tests) · [see what passed](#results) · [read the restart design](PAYLOAD-RESTART.md)

## How the design works

| Same cell count and reader rules | Ordinary loop | Möbius loop |
| --- | --- | --- |
| Edge route | Two separate tracks | One continuous track through both edge runs |
| After one longitudinal lap | Same edge run | Opposite edge run |
| After two longitudinal laps | Same edge run | Original edge run |
| Address check | Position and known edge run | Position and independently observed orientation |

The reader checks its observed position and orientation against the slot it expects to read. If either observation is missing or the address disagrees, it stops that read rather than choosing a slot. The matched control has the same number of cells. The difference being tested is **reader reach**, not storage density.

## What happens if a write stops?

The model writes the replacement into a separate staging area. It marks that payload complete before changing a persistent record that selects the active copy. After a modeled interruption, a cut before the selection changes returns the old payload. A cut afterward returns the complete new payload. An unreadable selector or an incomplete selected copy stops the read.

## Run the tests

From the repository root with Node.js installed. Both checks run offline without additional packages.

```sh
node research/RE-MOBIUS-EDGE-001/verify.js
node research/RE-MOBIUS-EDGE-001/verify-power-cut.js
```

## Results

| Checkpoint | Verified in the software model | Expected output |
| --- | --- | --- |
| 0.1 · Addressing | 11,076,800 transition comparisons and 360,640 resume checks across both routes | [Addressing fixture](fixture.json) |
| 0.2 · Interrupted writes | 2,726,400 modeled interruption states and 12,816,000 cases that must be rejected | [Restart fixture](power-cut-fixture.json) |

[Original addressing specification and test protocol](https://github.com/mitty93-lang/TheRiversEra/blob/d8cca1edebc3bb22d3fa5988078a3fed09336ffd/research/RE-MOBIUS-EDGE-001/README.md) · [Payload restart specification](PAYLOAD-RESTART.md)

## Next experiment

Test repeated updates and stale records to see whether a reader can recognize an old selection that looks valid. The physical experiment is a matched twisted and untwisted pair with the same material, reader, and cell count. Measure reachable cells, wrong-slot reads, and time to recover position after interruption. The current results establish the software behavior under modeled atomic steps. A physical reader, torn writes on real media, density, and durability have yet to be tested.

## Credit and license

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Use the [Synthicsoft attribution license](LICENSE-SYNTHICSOFT-ATTRIBUTION) (`LicenseRef-NULLIFY-Attribution-1.0`). Cite the track ID and the commit of the checkpoint you used.

## Later checkpoints

[Repeated writes](REPEATED-RESTART.md) · [Selector-copy faults](SELECTOR-COPY-FAULTS.md) · [Single-reader feasibility](SINGLE-READER-FEASIBILITY.md).
