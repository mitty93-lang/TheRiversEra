# CycleSNR

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## About

CycleSNR helps instrumentation teams decide which measurements in a repeated test differ enough from a reference to inspect. It fits a phase-aligned reference waveform, scores new cycles, and emits a line of JSON for each cycle. It works offline on existing equipment measurements; no access to a machine controller is required. Use it for repeatable lab processes, instrument fixture checks, or reviewing shifts in measurements before comparing runs. The source and open measurements let another team reproduce the benchmark and choose its own review threshold.

## Quick start (Python 3.10+)

```sh
python cyclesnr.py fit fixtures/reference.tsv --sample-rate-hz 10 > reference.json
python cyclesnr.py score reference.json fixtures/qualification.tsv --minimum-db 16 > quality.ndjson
python -m unittest discover -v
```

The second command emits one row per cycle with `quality_db`, `residual_rms`, `offset`, and `status`. Check the `review` rows first. A lower score indicates greater departure from the reference. A malformed input exits 2; discard partial output on any nonzero exit. Output file redirection is handled by the shell.

## Method and results

Provide one fixed-width tab-separated row of finite samples per cycle, with consistent units, phase alignment, and sample rate. The fit requires three to 512 reference rows. Scoring streams up to 100,000 rows, each with at most 8,000 samples. At each sample phase, the reference is the median of the corresponding calibration values. The score is 20 times the base-10 logarithm of centered reference RMS divided by residual RMS. Zero-signal and exact-match cases are reported explicitly without nonstandard JSON infinities. This is a template-to-residual ratio; residuals include physical process changes, phase shifts, offset, and noise. It is not a measurement of physical SNR or a fault diagnosis.

The full UCI FS1 benchmark trained on 100 measured cycles, then selected the second-lowest score among 40 later same-profile calibration cycles, yielding a 16.397 dB threshold. On the next 71 cycles of that profile, median score was 21.176 dB and none fell below the threshold. Of 1,994 other-profile cycles later in source order, median was 16.325 dB and 1,001 fell below the threshold. The chosen profile was a reliably selectable reference cohort, not a healthy reference. These are adjacent cycles from one rig and do not establish independence, causal diagnoses, or performance on other hardware.

To reproduce, obtain the exact source archive in [DATA-PROVENANCE.md](DATA-PROVENANCE.md) and run:

```sh
python benchmark.py '/path/to/uci-447.zip' > reproduced.json
```

Compare to `benchmark-results.json`. See [release notes](RELEASE-v0.1.0.md) and [license](LICENSE).
