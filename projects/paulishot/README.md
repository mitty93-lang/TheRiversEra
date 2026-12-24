# PauliShot v0.1.0

Translate finite-shot axis fidelity counts into simultaneous confidence bounds on a simulated Pauli channel. PauliInverse takes exact intervals; this release constructs conservative intervals from binomial counts, passes them through the unchanged verified simplex engine, and reports feasible average state fidelity and Pauli error bounds.

    python -I -B paulishot.py EXAMPLE.json

Use Python 3.10+. Supply confidence as a rational string and X, Y, Z shot records as [successes,total] with 1–120 shots. Omit unobserved axes. This is a synthetic-data inference workflow; it does not control or access any quantum device, nor take arbitrary input-state or readout errors into account. The examples assume fixed true binomial success probabilities per axis and independent identically distributed trials within each axis. The union guarantee needs no independence across axes. It does not cover data-dependent selection of which measurements to report.

For m observed axes, each exact binomial tail inversion receives (1−confidence)/(2m). Monotone integer polynomial tail evaluation on a 0.001 probability grid rounds outward, preserving coverage. The Bonferroni union bound gives simultaneous coverage for all measured axes. If the true model is Pauli, its corresponding probabilities are in the retained simplex set whenever the true axis fidelities are in the box. Reported extrema are conditional on this model. An empty intersection is reported directly, rather than silently projecting inconsistent measurements. Zero successes, all successes, absent axes and impossible counts have separate handling. The standalone invalid case exits 2 with no partial output.

The [original Clopper–Pearson paper](https://doi.org/10.1093/biomet/26.4.404) describes exact binomial limits. The code includes unchanged PauliInverse, independently checks a closed-form cubic endpoint, and enumerates the complete joint sampling outcomes on 16 fixed configurations under an independent-trials design. The proof, rather than those finite test fixtures alone, establishes the stated coverage.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.

## Current workbook v0.2.0

[Documentation](../../releases/RE-QUANTUM-SHOTS-001/v0.2.0/README.md) · [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/69a0ec9e08919c724ea0def7191a1248ad1ce0a7/releases/RE-QUANTUM-SHOTS-001/PauliShot-Confidence-Workbook-v0.2.0.zip). Extends the original single-study inference to simultaneously bounded, predeclared families of educational synthetic studies.
