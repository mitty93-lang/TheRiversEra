# MB-01 optical and data interface

Coordinates on the flat drawing: x along feed from one short end; y inward from the selected physical edge. Each run uses the same 24 station indices. Cell s occupies x = 10 + 10s to 20 + 10s mm, s = 0…23. Its center is x = 15 + 10s. The 10 mm guards at both ends are not data cells. A fixed registration dot is present per station.

| Field | Dot row, inward from edge | Rule |
| --- | --- | --- |
| Edge witness | 1.00 mm | Two chips read left to right. A = 10; B = 01. Zero or two chips is invalid. |
| Position | 2.80 mm | Five bits, least-significant first, covering stations 0…23. Values 24…31 are invalid. |
| Payload | 4.65 and 5.85 mm | Eight bits, four per row, least-significant first. For reproducibility: P = (37s + 83r + 17) mod 256, r=0 for A and 1 for B. |
| Parity | 4.65 mm, separate right-most slot | Population parity of position bits, edge ordinal and payload bits. Parity catches some reading errors, not authentication or all corruptions. |
| Registration | 1.00 mm, separate right-most slot | Fixed dot at 7.65 mm from cell start; distinguishes a cell from the guard. |

In the printed artwork, ordinary bit columns begin 0.90 mm from cell start and use 1.35 mm pitch. Read the witness and position before parsing payload. An external, predeclared target is the expected address; the fixture's own temporary position counter is not an independent check after interruption. The printed parity bit and two visual windows share a camera; occlusion, glare, and coherent errors can be correlated. The separate truth log is never given to the decoder during a scored trial.

When comparing runs, choose outcome `accept` only after the observed address matches the requested address, the registration and parity checks pass, and payload is readable. Any missing or contradictory cue is `hold` with a reason. If ground truth later shows an accepted address or payload was wrong, retain the accepted record so the analyzer can count the silent error.
