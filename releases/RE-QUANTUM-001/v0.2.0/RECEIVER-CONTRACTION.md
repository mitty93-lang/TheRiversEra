# StateRelay — receiver trace-distance contraction
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

The established StateRelay quantum-education programme simulates
teleportation using three qubits. This separate mathematical extension
examines the distinguishability of two possible single-qubit output
states under an idealized generalized amplitude-damping receiver map.
The inputs are two Bloch vectors in the unit ball and rational gamma
and thermal ground weighting. The output is the exact squared trace
distance before and after the map, its ratio and directional bounds.

    python -B receiver_contraction.py contraction-example.json
    python -B -m unittest -v test_receiver_contraction test_staterelay

For r=1−gamma, the receiver affine map multiplies x and y differences
by sqrt(r) and z differences by r; its common population offset cancels.
For qubit Bloch vector difference Δ, squared trace distance is |Δ|²/4.
After the map it is [r(Δx²+Δy²)+r²Δz²]/4. The normalized squared
contraction lies between r² and r; identical input vectors have
undefined ratio and zero distance. The example opposite unit vectors
(3/5,0,4/5) and its negative at gamma 1/4 have input squared distance 1
and output 63/100, between 9/16 and 3/4. The ground weighting cancels
from pairwise differences even though it changes each absolute state.

Independent explicit four-Kraus density-matrix calculations checked
11,532 state-pair/channel cases including complete relaxation and
identity. All seven tests passed, including exact original StateRelay
entry-point and teleportation tests. This is an isolated educational
channel calculation, not a physical teleportation/communications
experiment, hardware design, cryptography or protocol implementation.

Canonical exact public StateRelay v0.1.0 archive 7,847 B, SHA256
398f0082ffadc4922257f4abe4e2588dbf437164a95f3c1c3a2a8cd3ecd503a0
at commit 19a439b9e0eda6cc7663068619f44ef684c29a7e. The older local
archive container had different packaging bytes, its staterelay.py
matched exactly; immutable canonical bytes recovered and embedded instead.
Original MIT source preserved; new first-party attribution license
included. Private candidate pending separate release review.
