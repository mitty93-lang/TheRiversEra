# EnsembleLens Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. The Rivers Era quantum-information classroom research programme.

An offline exact one-qubit lesson comparing different declared mixtures of six named abstract pure states. Build each ensemble's density matrix, purity, Pauli X/Y/Z expectation and corresponding plus/minus outcome probabilities; inspect each named component's conditional outcome statistics; and compare the component probability distribution with the unlabelled density matrix. Complete reports distinguish two different ensembles that encode the same density matrix, and compare different density matrices using exact squared trace distance. This is abstract educational quantum-state mathematics, no device, experiment, communication protocol, cryptography, hardware, physical design or operational inference.

MeasurePath examines ordered gates and sequential projective measurements and postselection; StateRelay examines state-transfer fidelity; PauliShot examines finite-shot confidence bounds. EnsembleLens focuses on the nonuniqueness of a mixed-state decomposition and the distinction between its named preparation labels and abstract state when those labels are not retained. It does not introduce a gate sequence, estimate physical data, or reproduce those other workflows.

## Installation and start

Extract to a writable local folder. Python 3.10+ standard library only. No account or network.

    python -B ensemblelens.py study EXAMPLE.json report.json
    python -B ensemblelens.py verify report.json ACTUAL_SHA256

Use the digest printed by study. Open report.json in a JSON viewer or editor. Included example report SHA-256 d56303027b4fa8af0811712f285f3b91a7075a60d3791336c59a4b79307d22f3.

The first case compares equal mixtures of |0> and |1>, |+> and |->, and |+i> and |-i>. Their named component probability distributions are different, but each density matrix is the identity divided by two, purity one-half, and plus/minus probability one-half for each of the three axes. The named-label total variation between the first two ensembles is one despite zero density trace distance. A biased mixture of |0> with weight three-quarters and |1> one-quarter has a different density matrix, Z expectation one-half and plus-Z probability three-quarters. The second case compares the pure states |0> and |+>; squared trace distance is one-half. These are mathematical comparisons of declared abstract states only.

## Author a study

    {"schema":"rivers.ensemblelens.lesson.v1","cases":[{"id":"case-example","ensembles":[{"id":"ensemble-a","components":[{"state":"0","weight":"1/2"},{"state":"1","weight":"1/2"}]},{"id":"ensemble-b","components":[{"state":"+","weight":"1/2"},{"state":"-","weight":"1/2"}]}]}]}

Save as toy.json. Run study toy.json toy-report.json. Root fields schema,cases exact, schema rivers.ensemblelens.lesson.v1; 1–8 cases, each id,ensembles only. Unique case- prefix ID and lowercase letter followed by at most 29 lowercase letters/digits/hyphens. 2–6 ensembles per case, each unique ensemble- ID followed by lowercase letter and up to 23 lowercase letters/digits/hyphens, fields id,components. 1–6 components, each state,weight only. Allowed state names 0,1,+,-,+i,-i (as strings); no repeated named states within one ensemble. Weights positive integer or nonnegative rational string with up to six numerator/denominator digits, reduced denominator <=100, must sum exactly to one. Floats, booleans, malformed or duplicate JSON keys and unsupported fields reject. UTF-8 source <=32 KiB. No real data or arbitrary device interface.

## Mathematical results and meaning

The preserved MeasurePath exact rational matrix primitives build density matrices as weighted mixtures of the known one-qubit projectors. A density matrix entry is serialized as [real,imaginary] rational strings. Bloch coordinates are the expectation values of Pauli X,Y,Z, purity is trace(rho squared), and the plus probability of axis a is (1+expectation)/2. Each labelled component's plus probabilities are listed with its declared weight. The independent check sums those label-conditioned probabilities and verifies exact agreement with the unlabelled density matrix's measurement probability.

For each pair, the named weight total variation is one-half of the sum of absolute differences of the six declared component weights, padding omitted names with zero. A named weight difference compares the source description, not the distance between quantum states. For one-qubit density matrices the squared trace distance is one-quarter of the squared Euclidean difference of the Bloch vectors. This nonnegative exact rational is zero precisely for equal density matrices; it is the square of trace distance, not trace distance itself. The report also gives right-minus-left plus probability differences on each axis. Different decompositions can produce the same density, so no single-axis or density-based result can recover the original mixture labels from equality alone. Statements are limited to the supplied six-state abstract ensembles; this is not a physical discrimination task, cryptographic guarantee, or operational state recovery procedure.

## Reports and replay

Canonical JSON report contains exact original source bytes in base64, source SHA-256, retained and current engine digests, author credit, ordered case data, labelled component statistics, density and pair comparisons. Every result is a reduced rational string or explicit Boolean. Fresh report names are required. study writes a fresh file exclusively after complete validation; verify checks the separately retained trusted digest, rebuilds from exact embedded lesson and compares every byte. An altered record with a recomputed transport digest fails replay. A digest is an integrity reference, not a signature. Keep fictional inputs and reports local. Exit 0 success, exit 2 malformed lesson, file or verification failure.

## Qualification and provenance

    python -B -m unittest -v
    sha256sum -c SHA256SUMS
    python -OB package.py NEW.zip

Five integrated tests. Independent exact six-state Bloch-vector reference enumerates all 56 probability profiles in weight thirds; all 1,540 unordered profile pairs checked against native matrix construction, purity, trace distance-squared and label total variation; 9,240 independent axis probability comparisons. Exact examples, malformed input, native CLI and repinned altered report rejection, exclusive output and optimized mandatory-entry omission guard. Original MeasurePath source retained unchanged with complete exact published package and its nested historical source/license lineage. No physical or external qualification.

See PROVENANCE.md, NOTICE and canonical LICENSE-SYNTHICSOFT-ATTRIBUTION.
