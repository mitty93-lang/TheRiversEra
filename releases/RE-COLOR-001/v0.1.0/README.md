# ChromaMatch v0.1.0

ChromaMatch compares pairs of already measured CIELAB colors. It gives CIEDE2000 color difference and the simpler CIE76 Euclidean difference side by side. Apply an explicitly declared ΔE₀₀ limit to review a lab export or compare material samples under a consistent measurement condition.

Suitable for color-science education, design and materials quality records. It does not read an instrument, convert photos or hex/RGB values to measured CIELAB, or invent a universal acceptable difference. Enter comparable observations with the same reference white and measurement setup. The CLI recognizes a mismatch in specified condition labels, but cannot authenticate how the measurements were taken.

## Run

Python 3.10+; no dependencies or device access. CSV columns are `pair,reference_condition,sample_condition,L_ref,a_ref,b_ref,L_sample,a_sample,b_sample`. Use matching condition labels; for real data the label should document the illuminant, observer and other comparison-critical conditions. Supply `--limit` only when you have an applicable maximum. The judgment uses the value before display rounding.

```sh
python chromamatch.py example.csv --limit 2.5
python -m unittest -v
python package.py /tmp/ChromaMatch.zip
```

CIEDE2000 uses unit parametric factors (1,1,1). CIE76 is a comparison value, not evaluated against the ΔE₀₀ limit. In the published first two benchmark pairs, ΔE₀₀ values are 2.0425 and 2.8615 to four places. At the example limit of 2.5, the first passes and the second does not. The neutral, lightness-only case gives ΔE₀₀ = 20 exactly.

## Evidence

- [ISO/CIE 11664-6:2022](https://www.cie.co.at/publications/colorimetry-part-6-ciede2000-colour-difference-formula) defines the color-difference formula.
- [Sharma, Wu and Dalal, implementation notes and supplementary cases](https://www.hajim.rochester.edu/ece/sites/gsharma/ciede2000/) supplies independent benchmark values. Twelve published numerical reference points check chroma, neutral and opposite-hue branches. Benchmark numbers retain the original source attribution; this package does not reproduce the authors' code or full table.
- Forty-nine independently reduced lightness cases, symmetry, identical pairs, malformed records and the actual command-line entry are tested.

MIT source and tests make the calculation reproducible, including boundary and hue handling.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
