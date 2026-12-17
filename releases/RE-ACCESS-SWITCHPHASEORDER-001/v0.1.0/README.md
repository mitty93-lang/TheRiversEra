# SwitchPhaseOrder v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC · MIT.

SwitchOrder and SwitchOrderMix assumed selection began at the first slot. This follow-on studies a continually cycling keyboard-only scanning menu where a request can arrive at a declared integer phase. Arrival phase and requested item are independent synthetic distributions. Selection is modeled at the first eligible end-of-dwell tick at or after arrival. If a user cannot select at an exactly simultaneous boundary, this convention does not apply.

For cycle duration T and completion phase c, delay for arrival a is (c-a) modulo T. Precompute each completion phase's expected delay. For each subset, appending item i completes at the subset's total dwell regardless of prior order. Its weighted delay can therefore be added to the optimum for the preceding subset. Induction proves minimum expected latency over deterministic orders; reconstruct a witness. With uniform arrival over all T integer phases, each gate's delay distribution is exactly uniform on 0 to T-1; no ordering can improve its mean (T-1)/2.

Three unit dwells, requests weighted (7,2,1), arrivals always at phase two: restart-designed order A-B-C has expected wait 3/2 periods; phase-aware C-A-B gives 2/5. This is a modeled timing comparison, not experience, participant, or hardware evidence. The independent oracle enumerates all orders and simulates advancing the clock until the correct gate on 85 frozen models, checking the optimum and witness. Also checks the flat uniform-phase result and isolated CLI.
