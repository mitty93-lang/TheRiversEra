# Möbius edge storage medium and drive controller

**Design release Rev A · Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC**

## 1. Cartridge and tracking

The medium is a closed, half-twisted ribbon held by a keyed removable carrier. A locally flat section presents a single edge to the head, with the twist constrained away from the sensing window. Two small guard spans protect the seam from address decoding. The carrier and tensioning scheme must keep the same section in focus throughout transport, including when the opposite physical edge arrives after the seam. Preserve both edge witnesses on both readable orientations. A single uninterrupted boundary connects the two address runs; it does not make the base material larger or remove tracking tolerances.

The reference cartridge is hand-indexed and optical. Its coupon is 260 mm long and 38 mm wide, with 24 stations in each run. Mount the guides, position the head above the flat span, cap the active width to the specified edge window, and leave the seam and twist outside that span during initial alignment. See [O-01 optical station](drawings/O-01-optical-station.svg), [T-02 edge topology](drawings/T-02-topology-and-witness.svg), [M-03 artwork](drawings/M-03-printable-coupon.svg), and the [assembly instructions](assembly.md). An untwisted coupon of the same stock preserves a same-budget control.

## 2. Physical address and usable capacity

Let L be the number of station positions in each run. A physical address is `(edge, position)`, where edge A=0, edge B=1, and position is 0 through L−1. The linear slot address is `edge × L + position`. The controller reads the position and edge-run witness from separate recorded fields. The same position appears in both runs; a lost lap counter alone cannot distinguish it. A fixed registration mark establishes valid station windows. Unknown, contradictory, or out-of-range observations never produce a valid slot.

The Rev A coupon contains 48 physical sample sites. That count is not the number of user blocks. Usable capacity is measured after reserving bank redundancy, metadata, guards, any error correction, and spare cells. A writable implementation must publish its mapping and effective block count instead of extrapolating capacity from the ideal ribbon length.

## 3. Layer boundaries

| Layer | Input | Output |
| --- | --- | --- |
| Medium | physical motion and sensing | framed read window with independent address cues |
| Address decoder | registration, position, witness | verified physical slot or hold |
| Block mapper | media identity, logical block index | fixed bank and metadata locations |
| Record reader | known physical slot and candidate bank | complete payload with matching generation and integrity, or hold |
| Host adapter | authorized host read or write | block bytes and explicit status; no response based on a guessed slot |

The interface must keep requested and observed addresses separately. At a minimum, expose `OK`, `ADDRESS_UNKNOWN`, `MEDIA_MISMATCH`, `INTEGRITY_FAIL`, `GENERATION_CONFLICT`, `TIMEOUT` and `WRITE_DISABLED`. Use bounded retries. User data and raw optical frames are not required in normal status logs.

## 4. Writable record layout

Use two payload banks per logical block. A physical record identifies the media format, logical block, bank, generation, payload length, and integrity value. A completion marker commits the *bank record* only after payload and integrity fields are durably written and read back. Use a separate selector pair to control which bank can be returned. A trusted generation anchor is the source of freshness; it must survive restart and cannot be inferred from the two selector copies alone.

Before writing, validate media identity, requested address, current bank and generation. Construct and seal the inactive bank, verify it, write the first new selector, advance the durable anchor, then refresh the second selector. Advance the anchor only after the new selector and sealed bank are readable. Reclaim old storage only when the active selection can be recovered; after interruption, repair the stale selector through the same metadata validation before beginning another update.

## 5. Read and recovery

Acquire the slot from independent address cues. Read the trusted generation and available selectors. Accept a selector only when its generation matches the anchor and its bank is complete, correctly addressed and integrity-checked. If two eligible selectors conflict, return `GENERATION_CONFLICT`. If no eligible complete bank remains, stop and return the relevant error. Before anchor advancement the previous value remains eligible; after advancement only the complete new value is eligible. The controller must not silently fall back to an older generation after the anchor advances.

A real write-capable variant must specify a recording material, read/write transducer, error budget, and the mechanism behind each persistence barrier. Enable write access only after those mechanisms are chosen and verified on the actual device. Until then the printed reference returns `WRITE_DISABLED`. The fixed reader is a geometry choice, not an assumption that the material writes or retains data.

## 6. Build tracks contributors can take

- **Mechanical:** removable carrier, seam retention, locally flat head window, guide wear, manufacturable tolerances and a replaceable medium.
- **Media and optical:** durable marks or recording layer, independently readable phase witness, coverage across both orientations, and measured error behavior.
- **Controller:** address decoder, media map, verified selector and anchor transitions, bounded timeout handling, and a read-only host adapter.
- **Write path:** characterize recording and retention first, then implement persistence barriers and unsigned-to-durable recovery without changing the address format.
- **Usability:** install instructions, migration of old versions, media format reporting and clean failure messages; keep device capability clear.

Primary technical context: [Viro et al., quotient construction §21′5](https://webhomes.maths.ed.ac.uk/~v1ranick/papers/viro.pdf#page=163), [US3030041A half-track endless-tape design](https://patents.google.com/patent/US3030041A/en), and [IBM linear serpentine recording](https://www.ibm.com/docs/en/ts4500-tape-library?topic=media-lto-data-cartridge). These distinguish the established topology and tape precedent from the design choices documented here.
