# StateRelay Workbook v0.2.0 — RE-QUANTUM-001
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | The Rivers Era

StateRelay is a dependency-free educational one-qubit mathematical simulator. It reproduces the standard four measurement branches of textbook state teleportation and separately studies exact same-axis relaxation maps, their composition, squared trace-distance contraction, order envelopes, uniform labeled moments and finite order probability mass. These are isolated mathematical worksheets, not a physical quantum communication implementation.

## Quickstart

Extract and run Python 3.10+:

```sh
python -B staterelay_workbook.py workbook-example.json
python -B staterelay.py --alpha 1 --beta 1j --noise 0.2
python -B -m unittest discover -v
```

The example teleportation branch computation uses normalized complex state (1,i), four probability-1/4 outcomes, ideal fidelity 1 and modeled noisy fidelity 0.9. The separate channel worksheet gives effective gamma 3/4, mean final longitudinal coordinate 7/48 across uniform labeled orderings, variance 223/6912 and probability 1/2 of meeting or exceeding its example threshold 1/4. The original and all five native later modules remain runnable. No claims that the two worksheet sections describe a linked physical device.

## Inputs and outputs

The workbook contains teleportation (alpha and beta as real/imaginary coordinate pairs and noise between 0 and 1) and channel_study (state and comparison_state as rational Bloch vectors, channels containing gamma and ground_weight, threshold_z). Use integer or quoted rational/decimal strings with at most nine characters; the finite integrated study accepts 1–8 channels. See workbook-example.json. Existing standalone native modules have their separately documented bounds. Complex branch simulation uses floating-point arithmetic; exact finite channel reports use rational arithmetic. The output identifies the input by SHA-256, reports composition and effective pair contraction, verifies order coordinate within the envelope and matches distribution moments and contraction bounds against native functions.

## Native components

The original staterelay.py, receiver_contraction.py, receiver_composition.py, receiver_order.py, receiver_order_moments.py, receiver_order_law.py and all associated tests are preserved. See WORKFLOW-REFERENCE.md and RECEIVER-*.md for deeper mathematics. Tests include native quantum math reference sequences, exact permutation enumeration, integrated cross-checks and original CLI replay. WORKBOOK-EXPECTED.json contains the exact example output.

The math does not transfer particles, make a communications device, enable faster-than-light transmission or qualify physical hardware. Source-only; no external access. Original MIT grant and notice retained, exact Synthicsoft attribution license included.
