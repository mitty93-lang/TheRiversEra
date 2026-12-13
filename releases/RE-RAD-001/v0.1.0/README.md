# PlanckBands v0.1.0

PlanckBands calculates the wavelength of peak emission and the fraction of radiant energy in a wavelength band for an **ideal blackbody**. Compare a nominal solar temperature with warmer and cooler ideal stars using the same wavelength band.

This is a classroom calculation, not spectral measurement or a model of an instrument or distant target. Real stellar atmospheres have spectral lines and departures from an ideal curve. The reported energy flux is the ideal surface's emitted power per square meter, not irradiance at a distance. The wavelength-domain peak is different from the frequency-domain peak; the worksheet does not convert one into the other.

## Run

Python 3.10+; no dependencies, network or instrument control. CSV columns are `case,temperature_K,low_um,high_um`. The supported temperature range is 1000–100000 K and wavelength band edges range from 0.001–1000 micrometers, with strictly increasing edges within each band.

```sh
python planckbands.py example.csv
python -m unittest -v
python package.py /tmp/PlanckBands.zip
```

For 5800 K the wavelength peak is about 0.4996 µm, within the nominal 0.4–0.7 µm visible band. The fraction integrates the Planck spectrum in a transformed dimensionless coordinate x = hc/(λkT), normalized by π⁴/15. Panel Gauss–Legendre quadrature integrates to x=80; any omitted normalized high-x tail is less than 2×10⁻³⁰ in absolute fraction, so far-shortwave bands can print zero without implying physically exact zero. Surface flux follows σT⁴.

## Evidence

- [NIST CODATA 2022 constants](https://physics.nist.gov/cuu/pdf/wallet_2022.pdf#page=1) provides the SI constants and reference Stefan–Boltzmann value.
- [NIST Wien wavelength constant](https://physics.nist.gov/cgi-bin/cuu/Results?search_for=Wien+wavelength+displacement+law+constant) provides a separate wavelength-peak benchmark.
- [NASA ideal stellar blackbody spectra](https://science.nasa.gov/asset/webb/continuous-spectra-blackbody-curves-of-stars/) describes the ideal spectral setting. [NASA Earth Observatory](https://science.nasa.gov/earth/earth-observatory/climate-and-earths-energy-budget/) gives approximately 5800 K and a visible peak for the Sun's surface.
- A separately integrated exponential series checks band fractions and the truncated tail; full integral, additive adjacent bands, and scaling tests check distinct properties.

MIT source lets learners reproduce the calculation and inspect all conventions.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
