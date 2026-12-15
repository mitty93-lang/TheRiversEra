# Research and evidence

The Rivers Era starts with a question that a calculation or experiment can answer. It publishes the result with enough working material for another engineer to check it.

## What counts as a programme milestone

Start from a named [research track](research-tracks.md), identify its nearest published baseline, and state the gap that the new work closes. Publish a transferable output: a validated engineering model, an implemented prototype, a reproducible experiment, or a feasibility result that materially changes the design envelope. Record the independent comparison, adverse case, and conditions under which the result holds. A general-purpose utility belongs in the supporting inventory unless it closes a documented research gap and the release demonstrates that connection.

Standalone ATHOS proofs and calculation tools retain their independent research record. A programme track may cite one as a reference method; doing so does not turn the original publication into a programme milestone.

## Evidence levels

- **Calculation:** The model follows stated equations and units. Reproducible numerical results support claims about the model.
- **Simulation:** A numerical implementation executes defined cases and reports convergence, boundary behavior and differences from independent checks.
- **Prototype:** An implemented workflow runs on declared inputs and returns observable outputs. A prototype does not establish deployment readiness.
- **Physical experiment:** A measurement comes from identified equipment, conditions and controls. Report uncertainty and repeatability against the measurement procedure.

A release can combine levels. Passing software tests does not establish a physical capability. A failed material combination, model that ties a baseline, or result that narrows a feasible range belongs in the record.

## Publication sequence

1. Name the question and the observable result that would answer it. Record the scientific or technical sources and their reuse terms.
2. Write the implementation, a measurable baseline and an independent check. Test input boundaries and adverse cases before packaging.
3. Record measured behavior, units, environment, assumptions and the reasons behind changes. Run the packaged entry point from a clean directory.
4. Publish the source, reproducible ZIP, original license, checksum and immutable receipt. Download the public archive and verify it again.

Every project has a permanent landing page. Every version has a separate page containing the actual code or artifact, quick start, evidence and applicability. Later versions add new evidence without changing earlier releases. See [contributing](../CONTRIBUTING.md) for reproductions and corrections.
