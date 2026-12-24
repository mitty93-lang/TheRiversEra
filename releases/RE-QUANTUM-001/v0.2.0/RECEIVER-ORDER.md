# StateRelay exact same-axis order envelope
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

Educational isolated one-qubit math: for a finite list of same-axis
generalized amplitude damping maps, find minimum and maximum longitudinal
Bloch coordinate over all permutations of that list. No physical system,
communication protocol or device is configured.

With transversal scale squared r=1-gamma and longitudinal offset
t=gamma(2q-1), swapping adjacent maps i,j changes the resulting local
offset by 2 gamma_i gamma_j (q_j-q_i) when ordered i then j instead of
j then i. Later maps multiply this difference by nonnegative factors.
Thus sorting q ascending produces a maximum, sorting descending a
minimum; zero damping and tied q can create equivalent orders.
Transverse magnitude scaling stays identical. The two extremal z
values give the maximum squared trace distance between order outputs.
This bounds a finite set; it does not assert every intermediate value
is achievable.

    python -B receiver_order.py order-example.json
    python -B -m unittest -v

Sample minimum -1/12, maximum 3/8, width 11/24 and squared trace
distance 121/2304. Independent exact diagonal occupation evolution
checked 45,000 permutations across 1,875 scenarios; all 11 native tests
passed including 10,368 earlier Kraus sequence comparisons and 11,532
single-channel comparisons. Private candidate; original parent and
attribution preserved.
