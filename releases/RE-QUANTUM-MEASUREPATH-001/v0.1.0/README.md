# MeasurePath Studio v0.1.0

**The Rivers Era · Quantum information research programme**  
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

MeasurePath Studio is a complete offline educational study workflow for understanding how explicitly ordered quantum measurements change a one- or two-qubit mathematical state. It prepares a declared pure or mixed state, applies a bounded sequence of abstract gates and Pauli projective measurements, enumerates every measurement record, shows both conditioned and unconditioned final density matrices, and compares separately declared experiments. The output is exact rational arithmetic, not simulated physical instrument readout or a sampled Monte Carlo estimate.

The project extends StateRelay and PauliShot at a genuinely different level: StateRelay studies teleportation and exact simulated channel/order statistics; PauliShot derives conservative confidence ranges from synthetic finite-shot counts. MeasurePath instead exposes the disturbance caused by successive projective measurements themselves, including classical outcome records, complementary-observable order and postselection. BellSignal and BellRepeat focus on correction errors and persistent retransmission; DistillPlan on idealized purification count and quality. This study performs none of those operational optimizations. Two exact upstream workbook archives are retained for provenance, separately from the new measurement-path engine.

## Quickstart

Standard-library Python 3.10+; no network, accounts, laboratory equipment or third-party dependencies. Extract to a new directory:

    python -B measurepath.py study EXAMPLE.json report.json

The command creates a fresh content-pinned JSON report and prints its SHA-256. It refuses overwrite. To see the classroom-readable comparison and verify the full report:

    python -B measurepath.py show report.json ACTUAL_REPORT_SHA256
    python -B measurepath.py verify report.json ACTUAL_REPORT_SHA256

Use the exact printed pin. The report contains the original input bytes in base64, the parsed study, raw input digest, current engine file digest, exact outputs, and lineage archive pins. Verification checks the trusted report pin, decodes the original input, repeats the complete calculation, and compares the entire canonical report bytes. An edited report with a recomputed outer hash but changed results or mismatched raw input is rejected. A digest verifies byte consistency relative to a trusted pin; it is not an identity signature, trusted timestamp or encryption. Keep reports local.

Use python -B measurepath.py --help for CLI commands. Windows users can substitute py -3 and calculate SHA-256 with Get-FileHash -Algorithm SHA256. No output is produced for invalid study input; the error exit code is 2.

## Study format

The root object contains exactly schema, qubits, preparation, plans, and observables. The schema is measurepath.study.v1; choose 1 or 2 abstract qubits. Qubit 0 is the most significant coordinate in computational basis ordering. All fields are data, not executable source.

A preparation is a list of 1–8 weighted components. Exact positive rational weights must sum to 1. A component may have product plus weight, using one of 0, 1, +, -, +i, -i per qubit. For two qubits, named Bell components phi+, phi-, psi+, psi- are also available with bell plus weight. Integers or bounded rational strings such as "2/3" represent probability. Ordinary floating-point numbers are rejected as input probabilities.

Each plan has a unique name, operations, and postselect. Each contains 1–12 operations including 1–6 individually labeled measurements. Declared gates:

- {"gate":"H","qubit":0}: abstract Hadamard.
- I, X, Y, Z, and S use the same one-qubit field contract.
- {"gate":"CNOT","control":0,"target":1}: two-qubit abstract controlled-NOT, with distinct valid qubit indices.
- {"measure":"XX","label":"xx"}: a two-qubit Pauli product measurement. For a single-qubit measurement on the first of two qubits, use ZI, XI, or YI. All-I observables are rejected.

The optional conditional event is represented by a required postselect object, which may be empty, or may specify exact measurement labels with outcomes +1 or -1. This does not change the unconditioned calculation. It defines a separate reported subset; unreachable conditions yield probability 0 and no invented normalized state. Independently requested observables are a unique list of 1–15 nontrivial Pauli words of proper length.

## What the engine calculates

A density matrix starts with exact rational real and imaginary components. For an abstract unitary gate, it applies the ordinary conjugation map. For a declared Pauli observable P with eigenvalues ±1, it applies the two projectors (I ± P)/2 to each existing unnormalized branch. Every outcome record remains explicit, including impossible outcomes with probability zero. Gates preserve each branch trace. The final branch traces sum exactly to 1; the unconditioned state is the sum of all unnormalized leaves. For a nonzero postselected subset, retained leaves are summed and normalized by total probability.

For each state the report shows exact complex density matrix, purity Tr(ρ²), and expectation of requested Pauli observables. Matrix elements are pairs of rational strings [real, imaginary] in computational basis. Each measurement has a +1/-1 marginal. Comparisons report unconditioned expectation changes and the change in declared retained probability relative to the first plan. Individual branches are ordered deterministically with +1 before -1.

This distinction matters because an intermediate measurement can alter an otherwise unchanged state and the distribution of later outcomes. A seemingly identical final unconditioned state can still have a different classical record distribution and different postselected final states. No physical implementation, transport, or real laboratory qualification is implied.

## Reproducible teaching example

The bundled example starts with two abstract zero qubits and uses H and CNOT to prepare the textbook Bell state. Three plans then ask separate questions.

1. The commuting XX and ZZ measurements both return +1 with probability 1, leave the Bell-state expectations XX=1 and ZZ=1, and retain purity 1.
2. Measuring Z on the first qubit before XX gives four outcome pairs of probability 1/4 each. The unconditioned final purity is 1/2 and XX expectation is 0; selecting local=+1 and xx=+1 retains mass 1/4 and gives conditional XX=1.
3. Measuring XX before Z on the first qubit gives xx=+1 with probability 1. The two local outcomes each have probability 1/2. The same selected record retains mass 1/2, but its final conditional XX expectation is 0 and ZI expectation is 1.

Thus the two orders have the same unconditioned purity and reported average observables in this particular example, yet their retained probabilities and conditioned states differ. The included EXAMPLE-REPORT.json is the exact generated report. Its SHA-256 is recorded in TEST-RESULTS.md.

## Qualification

    python -B -m unittest -v test_measurepath.py

The eight tests cover exact noncommuting and commuting examples, Bell coherence disturbance, impossible/possible conditioning, complex Y/S gates, H+CNOT preparation, malformed data, and actual fresh CLI export/verification/no-overwrite. The independent reference uses floating complex state vectors and direct per-amplitude gate rules, never the main density-matrix implementation. It evaluates 192 declared synthetic one/two-qubit mixtures and three-measurement sequences, checking all 1,536 outcome leaves, conditional density matrices, nonselective states, expectation, purity and retained-state probabilities to tight numerical tolerances. Exact arithmetic is the report engine; numerical reference agreement does not certify physical apparatus.

Input and output bounds: 32 KiB source JSON; at most 2 qubits, 8 components, 8 plans, 12 operations and 6 measurements per plan (64 leaves per plan); 8 MiB report. These keep a classroom exercise reproducible. There is no optimization of communications systems, live data, sensor access, encryption workflow, device operation, telemetry or external calls. The mathematical model assumes ideal declared gates and projectors.

## Files and attribution

- measurepath.py: exact study/verify/show CLI.
- reference.py: independent floating-complex statevector oracle used only by tests.
- test_measurepath.py: analytic, independent and actual CLI tests.
- EXAMPLE.json, EXAMPLE-REPORT.json: reproducible fictional classroom study and report.
- upstream/: exact immutable StateRelay and PauliShot current public workbook archives, with their original source and terms retained.
- PROVENANCE.md, CITATION.cff, NOTICE, LICENSE-SYNTHICSOFT-ATTRIBUTION: original programme and first-party license.
- TEST-RESULTS.md, SHA256SUMS: measured qualification and file integrity.

All new source is attributed to Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Parent archives preserve their original terms. Source-only educational research; no laboratory, device or production qualification.
