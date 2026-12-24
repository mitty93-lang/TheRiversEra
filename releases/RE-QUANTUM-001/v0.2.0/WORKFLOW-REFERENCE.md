# StateRelay v0.1.0

StateRelay is a standalone educational simulator for the standard one-qubit teleportation protocol. It follows each possible measurement outcome, shows the receiver's correction, then computes how closely the recovered state matches the original. Classroom demos can repeat each branch; technical readers can audit the gates against the complex state vector.

**Attribution:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Licensed under MIT.

## Quickstart

Requires Python 3.8 or later. No packages, connection, tokens or hardware required.

```sh
python staterelay.py --alpha 1 --beta 1j --noise 0.2
python -m unittest discover -v
```

The first command normalizes `(1, i)` and prints JSON. Expect four outcomes, each with probability 0.25, ideal fidelity 1, noisy fidelity 0.9, and a computational-basis classical fidelity of 0.5 for this input. A uniform unknown-qubit estimate from one copy using classical communication alone has average fidelity at most 2/3. The 0.5 sample number is state-specific and does not replace the uniform-state benchmark.

## Protocol and model

Write the input as `a|0> + b|1>`. Prepare a shared Bell pair using Hadamard on wire 1 and CNOT from wire 1 to wire 2. Alice owns wires 0 and 1, Bob wire 2. Alice applies CNOT from wire 0 to wire 1, then Hadamard on wire 0, and measures. Enumerating computational-basis amplitudes gives these unnormalized Bob vectors:

| Alice bits | Bob amplitudes before correction | Applied correction |
|---|---|---|
| `00` | `(a, b)/2` | Identity |
| `01` | `(b, a)/2` | X |
| `10` | `(a, -b)/2` | Z |
| `11` | `(-b, a)/2` | X then Z |

After conditioning on an outcome and correcting, Bob has the input state. Alice's original is no longer available as an independent copy. Before the classical bits arrive, Bob cannot identify which correction to apply. The protocol transfers a **quantum state**, not the particle carrying it, and does not enable faster-than-light communication.

The noise slider models a resource that is the ideal Bell state with probability `1-p` and maximally mixed with probability `p`. The ideal branch amplitudes remain in the output, while the corrected noisy state has fidelity `(1-p)F_ideal+p/2`. For an ideal pure input this is `1-p/2`, reaching the uniform classical benchmark at `p=2/3`. This single-parameter model does not represent all hardware noise. Gate paths are enumerated using standard double-precision complex arithmetic.

## What the package contains

- `staterelay.py`: dependency-free simulator and JSON CLI.
- `test_staterelay.py`: branch, complex-phase, noise, baseline and CLI tests.
- `PROVENANCE.md`: protocol and comparison references.
- `package.py`: deterministic ZIP and SHA-256 output.
- `example-report.json`: exact CLI example generated from the source in this release.

To rebuild a package from these files, run `python package.py ../StateRelay-v0.1.0.zip`. Compare the printed SHA-256 across builds. Unzip into a clean directory, rerun the tests, and repeat the quickstart.

## Receiver trace-distance contraction
See [RECEIVER-CONTRACTION.md](RECEIVER-CONTRACTION.md) for pairwise receiver-channel mathematics.

## Same-axis receiver composition
See [Receiver composition](RECEIVER-COMPOSITION.md) for exact effective channel parameters and sequence-order effects.

## Exact order envelope
See [Receiver order](RECEIVER-ORDER.md) for exact educational bounds over same-axis channel permutations.

[Exact uniform ordering moments](RECEIVER-ORDER-MOMENTS.md) extends the ordering envelope.

[Exact finite order probability law](RECEIVER-ORDER-LAW.md) adds probability mass and inclusive thresholds.
