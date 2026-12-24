# StateRelay uniform permutation moments
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

For the earlier educational one-qubit channel ordering problem, calculate
the exact mean and variance of longitudinal coordinate under uniformly
random labeled order, rather than only the extremal values.

    python -B receiver_order_moments.py order-example.json
    python -B -m unittest -v

Condition on the last map in a subset; if its affine form is rz+t, its
first and second raw moments are rE[z]+t and
r²E[z²]+2rtE[z]+t². Average over all last maps. This subset recurrence
avoids enumerating every permutation; the implementation limits input to
12 maps. The example yields mean 7/48 and variance 223/6912. Independent
diagonal population evolution checked 10,476 labeled permutations.
All 14 existing and new tests pass. These are abstract educational
isolated-qubit calculations, not hardware or communication qualification.
