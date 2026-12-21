# Möbius Edge Storage — Complete Project 0.5

**RE-MOBIUS-EDGE-001 · Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC**

This is the complete downloadable engineering project for the proposed Möbius-edge storage medium. It includes the software models for addressing, payload restart, stale-generation handling, selector-copy recovery, and single-reader reach, together with their fixtures and the matched optical bench design.

## Start here

- [Project overview](README.md)
- [Addressing checks](verify.js) and [fixture](fixture.json)
- [Interrupted writes and restart](PAYLOAD-RESTART.md)
- [Repeated writes and stale generation](REPEATED-RESTART.md)
- [Selector copy faults](SELECTOR-COPY-FAULTS.md)
- [Single-reader comparison and optical bench protocol](SINGLE-READER-FEASIBILITY.md)
- [Recorded single-reader replay](reader-reach-result.json)
- [Per-file checksums](SOURCE-SHA256SUMS)

The ZIP preserves the repository layout under `research/RE-MOBIUS-EDGE-001/`. The run commands in the project documents work from the extraction root. The prior checkpoint is f47b4e38c91d88e814c6fb348fc188417bae7e1b. The download contains research software and a bench design, not a manufactured or mountable drive.

[NULLIFY Attribution License 1.0](LICENSE-SYNTHICSOFT-ATTRIBUTION) · `LicenseRef-NULLIFY-Attribution-1.0`.
