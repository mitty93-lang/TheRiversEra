#!/usr/bin/env python3
"""StateRelay: exact branch enumeration for a three-qubit teleportation circuit."""
import argparse
import json
import math
import sys

INV_SQRT2 = 1 / math.sqrt(2)


def validate(alpha, beta):
    amplitudes = complex(alpha), complex(beta)
    components = [z.real for z in amplitudes] + [z.imag for z in amplitudes]
    if not all(math.isfinite(x) for x in components):
        raise ValueError("Amplitudes must be finite")
    norm = math.hypot(*components)
    if norm == 0 or not math.isfinite(norm):
        raise ValueError("Amplitudes must define a finite nonzero state")
    return tuple(z / norm for z in amplitudes)


def hadamard(vec, wire):
    mask = 1 << (2 - wire)
    output = []
    for i in range(8):
        low, high = i & ~mask, i | mask
        output.append((vec[low] + (-1 if i & mask else 1) * vec[high]) * INV_SQRT2)
    return output


def cnot(vec, control, target):
    c, t = 1 << (2-control), 1 << (2-target)
    return [vec[i ^ t if i & c else i] for i in range(8)]


def fidelity(target, recovered):
    value = abs(sum(x.conjugate() * y for x, y in zip(target, recovered))) ** 2
    return min(1.0, max(0.0, value))


def probability(p):
    if isinstance(p, bool) or not math.isfinite(p) or not 0 <= p <= 1:
        raise ValueError("Noise must be in [0, 1]")
    return float(p)


def encode(vec):
    return [[float(z.real), float(z.imag)] for z in vec]


def simulate(alpha, beta, noise=0):
    """Return all ideal measurements and fidelity under modeled Bell-pair mixing."""
    p = probability(noise)
    target = validate(alpha, beta)
    # Start with input |psi> on wire 0 and |00> on wires 1 and 2.
    state = [target[0], 0j, 0j, 0j, target[1], 0j, 0j, 0j]
    state = cnot(hadamard(state, 1), 1, 2)
    # Alice applies CNOT and H before measuring her two wires.
    state = hadamard(cnot(state, 0, 1), 0)
    branches = []
    for a in range(2):
        for b in range(2):
            i = (a << 2) | (b << 1)
            v = state[i:i+2]
            weight = sum(abs(z) ** 2 for z in v)
            x, y = [z / math.sqrt(weight) for z in v]
            corrected = [y, x] if b else [x, y]
            if a:
                corrected[1] *= -1
            ideal = fidelity(target, corrected)
            branches.append({
                "alice_bits": f"{a}{b}", "probability": weight,
                "correction_order": (["X"] if b else []) + (["Z"] if a else []),
                "ideal_bob_amplitudes": encode(corrected),
                "ideal_fidelity": ideal,
                "noisy_fidelity": (1-p)*ideal + p/2,
            })
    return {
        "input_amplitudes": encode(target), "noise": p, "branches": branches,
        "classical_z_measure_prepare_fidelity": sum(abs(z) ** 4 for z in target),
        "uniform_unknown_qubit_classical_limit": 2/3,
        "mean_channel_fidelity": sum(row["probability"]*row["noisy_fidelity"] for row in branches),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--alpha", type=complex, default=complex(1),
                    help="|0> complex amplitude; Python form, e.g. 0.5+0.5j")
    ap.add_argument("--beta", type=complex, default=complex(1j),
                    help="|1> complex amplitude; nonzero pair normalized automatically")
    ap.add_argument("--noise", type=float, default=0,
                    help="fraction of maximally mixed resource state [0,1]")
    args = ap.parse_args(argv)
    try:
        report = simulate(args.alpha, args.beta, args.noise)
    except ValueError as err:
        ap.error(str(err))
    print(json.dumps(report, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
