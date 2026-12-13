# Dataset provenance

Measured data: Nikolai Helwig, Enis Pignanelli, and Andreas Schütze (2015),
*Condition monitoring of hydraulic systems*, [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/447/condition%2Bmonitoring%2Bof%2Bhydraulic%2Bsystems). [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

- `fixtures/reference.tsv`: exact source rows 1–12 from `FS1.txt`.
- `fixtures/qualification.tsv`: exact source rows 141 and 2205, in that order.
- FS1 records volumetric flow for 60-second laboratory cycles, sampled at 10 Hz; each row is a separate cycle. The files here select rows only. They do not change sample values.
- [Full source archive](https://archive.ics.uci.edu/static/public/447/condition+monitoring+of+hydraulic+systems.zip) SHA-256: `24128aad2ee45eea7e6b63ebbd9992cdf25d0483a2cebefbfc13bc69079af1f2`.
- Full FS1 SHA-256: `7ff09b17047f776befc136b7902bc7bd4419f96dc107a7ae94d8c412effe0375`.
- Full profile.txt SHA-256: `867987ca884b2f0fd607ad3918329eba887d095af2befa21122cea518eaa584a`.

The original software and documentation are MIT licensed. The source dataset and its sampled fixture files remain CC BY 4.0. This project contains no neural, medical, or other biological data.
