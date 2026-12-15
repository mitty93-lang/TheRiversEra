# ChoiRange

For two simulated Pauli channels given as Bell probability vectors, find the sharp range of Choi entanglement negativity over an interval of unknown mixing weights. It extends the BellSignal/PauliInverse programme from fidelity to entanglement survival; there is no device involvement.

Expand the Bell projectors in the computational basis, transpose the second subsystem and diagonalize in the Bell basis. The resulting eigenvalue multiset is {1/2-p_i}. At most one p_i exceeds 1/2, so negativity is max(0,max(p_i)-1/2). Along the mixture each p_i is affine. The upper envelope reaches extrema at an interval endpoint or an intersection of lines. Clipping at zero preserves the extrema. Exact fractions and their attaining weights are returned. Two endpoint channels can both carry entanglement while interior mixtures have zero negativity; the example has 2/5 at either endpoint and zero at weight 1/2.

Run `python -I -B choirange.py EXAMPLE.json`. Inverted intervals exit 2. Tests use a separately formed partial-transpose matrix and explicit Bell eigenvectors.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
