# RefractionDesk v0.1.0

**The Rivers Era · Optical interface science · RE-OPTIC-002**

Compare what happens to light when it crosses a clean boundary between two transparent materials. Enter two refractive indices and an incidence angle. RefractionDesk calculates reflected and transmitted power fractions for either polarization, shows the special Brewster and critical angles, and exports angle sweeps for comparison or a spreadsheet. It runs entirely offline.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Use it

```sh
python refractiondesk.py angles 1 1.333
python refractiondesk.py angles 1.333 1
python refractiondesk.py point 1 1.333 45
python refractiondesk.py sweep 1.333 1 0 80 5 --csv
python -m unittest -q
```

Angles are measured from the interface normal, in degrees below 90°. Specify the incident medium first and the transmitted medium second. The worksheet uses real positive indices, one flat interface, nonmagnetic and lossless media, and unpolarized light as the average of the two power fractions. It does not predict absorption, surface roughness, coatings, multiple bounces, color effects, or hardware performance. At the critical angle the refracted direction is along the interface with no transmitted normal power; beyond it the program reports total internal reflection. Equal indices transmit without a distinct Brewster angle.

## Independent checks

- [MIT OpenCourseWare Fresnel and power-flow notes](https://ocw.mit.edu/courses/6-007-electromagnetic-energy-from-motors-to-lasers-spring-2011/082040cbe101109ac9f87e94a75ea5b5_MIT6_007S11_lec33.pdf) give the power model. The suite evaluates a separate sine/tangent form and checks conservation and reciprocal geometries.
- [OpenStax University Physics, Polarization](https://openstax.org/books/university-physics-volume-3/pages/1-7-polarization) places the air-to-water Brewster angle at about 53.1°. [Total Internal Reflection](https://openstax.org/books/university-physics-volume-3/pages/1-4-total-internal-reflection) gives the water-to-air critical angle as about 48.6°. The exact CLI returns 53.123225760° and 48.606626391° using water index 1.333.
- A normal-index transition from 1.0 to 1.5 reflects exactly 4% under this model. A reversed-angle test compares 89 independent incidence cases across both polarizations.

Python 3.10+; original source MIT. See the included JSON and CSV results, and rebuild with `python package.py rebuilt.zip`.
