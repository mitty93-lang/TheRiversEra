# BenchDatum v0.1.0

BenchDatum converts a measured bench length to the length it represents at a chosen reference temperature. Compare a specimen and master after correcting each one independently, and see whether their declared measurement bounds lie wholly inside or outside a comparison tolerance or overlap its edge.

Intended for dimensional-metrology educators and technicians reviewing workshop measurements offline. It does not qualify an instrument or certify a part. It models free, uniform linear thermal expansion near the reference, not gradients, fixturing stress, temperature-dependent material properties, or actual instrument performance.

## Run

Python 3.10+; no dependencies or network calls.

```sh
python benchdatum.py example.json
python -m unittest -v
python package.py /tmp/BenchDatum.zip
```

The JSON uses decimal strings so inputs are exact. For each specimen or master enter length in mm, temperature in °C, and expansion coefficient in µm/(m·°C) as `["nominal", "half_range"]` pairs. Set `reference_c` explicitly; 20 °C is the standard reference for dimensional measurements. A master and comparison tolerance (µm) are optional. Bounds combine all independent possibilities without estimating their probabilities and are given by extrema over input corners. A zero half-range is an exact declared input. The model inverses the linear relation `L_observed = L_reference * (1 + CTE * ΔT / 1e6)` using exact rational arithmetic; output intervals round outward.

The example uses NIST's aluminum/steel dimensional comparison at 25 °C with illustrative half-ranges. The nominal results are both 100 mm at 20 °C. The declared ranges overlap the 0.5 µm comparison boundary, despite the nominal difference being zero.

## Evidence

- [NIST Monograph 180, thermal expansion example](https://nvlpubs.nist.gov/nistpubs/Legacy/MONO/nistmonograph180.pdf#page=30): a 100 mm steel gauge with coefficient 11.5 grows 1.15 µm for 1 °C.
- [NIST Monograph 180, aluminum and steel comparator](https://nvlpubs.nist.gov/nistpubs/Legacy/MONO/nistmonograph180.pdf#page=32): the 25 °C nominal difference of 6.25 µm reduces to zero when normalized to 20 °C.
- [NIST Engineering Metrology Toolbox](https://emtoolbox.nist.gov/faq/faq.asp): the 20 °C convention and a 100 mm worked example at 23 °C.
- Tests compare corner bounds with a separate high-precision Decimal grid, including a sign-changing coefficient and temperatures either side of the reference.

MIT source lets students and labs reproduce the worksheet and inspect its rounding and comparison rules.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
