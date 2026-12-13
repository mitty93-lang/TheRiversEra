# CrestSpan v0.1.0

CrestSpan compares wavelength, crest speed and wave-envelope speed for a chosen period and idealized uniform water depth. It also shows how far the shallow- and deep-water classroom shortcuts depart from the finite-depth calculation.

Use it for oceanography coursework and checking arithmetic in linear wave studies. The model describes small-amplitude gravity waves in still water over uniform depth. It has no locations, current, changing bottom, wave heights, breaking, storm models, route planning or safety predictions.

## Run

Python 3.10+; no network, dependencies or hardware. Enter CSV columns `case,period_s,depth_m`. Periods are limited to 1–120 seconds and depth to 0.05–10,000 meters. Standard gravity 9.80665 m/s² is explicit. Results are numbers formatted as strings for stable reporting. Approximation errors are relative to the finite-depth solution.

```sh
python crestspan.py example.csv
python -m unittest -v
python package.py /tmp/CrestSpan.zip
```

CrestSpan solves ω² = g·k·tanh(kh) by bracketing the nondimensional wavenumber kh. Wavelength is 2π/k; phase speed is ω/k, and group speed is the derivative dω/dk. Output includes the relative residual so readers can check the numerical inversion, not the applicability of linear theory.

## Evidence

- [MIT surface gravity wave lecture](https://ocw.mit.edu/courses/12-802-wave-motion-in-the-ocean-and-the-atmosphere-spring-2008/fca533a5edb5f5d3e975ec4c2e63019f_MIT12_802S08_lec03.pdf#page=10): finite-depth dispersion relation and shallow-water limit.
- [MIT Hydrodynamics, free surface waves](https://ocw.mit.edu/courses/2-016-hydrodynamics-13-012-fall-2005/resources/2005reading7/): phase versus group speed and dispersion.
- [NOAA Mariners Weather Log equation 9](https://vos.woc.noaa.gov/MWL/201512/waveheight.shtml): approximate deep-water wavelength 1.56 T². The 10-second deep-water case yields about 156.08 m; group speed is half phase speed in this case to displayed precision.
- Independent checks construct periods from known kh, finite-difference the frequency curve to check group speed, and test convergence toward the published shallow limit. All illustrative inputs are idealized cases, not field observations.

MIT source allows reproduction and review of the boundaries and solver.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
