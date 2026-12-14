# DecayReview v0.1.0

DecayReview helps audiovisual engineers and acoustics students review a recorded room impulse response. It reads a local PCM WAV, builds a broadband energy-decay curve, and reports T20 and T30 reverberation estimates, fit quality, clipping and early-to-late clarity. It can export reproducible energy bins for inspection without sharing the original waveform.

```sh
python -B decayreview.py analytic-control-energy.csv --require-usable-t20
python -B -m unittest discover -v
```

For a recording, select `--channel` and set `--onset-ms` to the measured arrival of the direct response. The default onset is file start; the program does not guess or trim the onset for you. Choose `--bin-ms` from 1–20 ms to trade time resolution against noise sensitivity. The optional `--emit-energy-csv` creates an auditable table of mean-square energy bins, which can be passed back into the analysis. Clip detection is only available for WAV input. Supports uncompressed 16-, 24- and 32-bit integer PCM at 8–192 kHz, up to 30 seconds and 20 MB.

The [Schroeder backward integration method](https://www.ee.columbia.edu/~dpwe/papers/Schro65-reverb.pdf) integrates squared impulse response energy from the end back toward the direct arrival. DecayReview fits -5 to -25 dB for T20 and -5 to -35 dB for T30 and extrapolates each fit to 60 dB. It does not subtract estimated noise, and labels a fit if its tail falls within 10 dB of its conservative noise estimate. These are broadband screening measurements rather than frequency-band certification. T20 strict mode exits 1 with a readable report when the fit is not usable or PCM clipping is present.

The included table is a generated 0.63-second exponential calibration trace, not a site recording. The same entry point recovered 0.25, 0.63 and 1.21 seconds from independently generated PCM recordings of known analytic slopes and reproduced the closed-form clarity check. Tests additionally cover WAV-to-CSV reproducibility, channels, missing bins, clipping and inadequate dynamic range.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT license for original code.
