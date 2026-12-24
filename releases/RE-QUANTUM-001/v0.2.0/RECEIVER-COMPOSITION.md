# StateRelay exact same-axis receiver channel composition
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

For an isolated one-qubit mathematical example, concatenate up to 32
generalized amplitude damping maps with a common longitudinal axis.
Each channel has rational damping gamma and ground weight q.

Write r=1-gamma and t=gamma(2q-1). The longitudinal coordinate
transforms as z'=rz+t, while transverse magnitudes scale by sqrt(r).
Compose in order: R'=rR, T'=rT+t, starting from R=1,T=0.
The entire sequence has effective damping 1-R and ground weight
(1+T/(1-R))/2 whenever R differs from one. Purely rational quantities
include output z, transverse magnitude squared, purity and pairwise
squared trace-distance ratio bounds [R²,R].

The displacement may depend on order. Reversing the input channel
sequence leaves R unchanged but can change T. The same starting state
has squared trace distance (T-T_reverse)²/4 between the two outputs.

    python -B receiver_composition.py composition-example.json
    python -B -m unittest -v

The example yields effective damping 2/3 and weight 1/2, transverse
squared 1/6, output purity 7/12, and forward/reverse squared distance
1/36. Independent explicit Kraus matrix calculations matched 10,368
three-channel cases and previous 11,532 single-channel cases. All nine
native tests passed after correcting a test construction parenthesis
(the initial failure is preserved). Abstract one-qubit channel
mathematics only, with no physical communication or device claim.
Private candidate, original attribution and license preserved.
