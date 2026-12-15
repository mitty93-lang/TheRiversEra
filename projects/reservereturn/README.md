# ReserveReturn

Find phase-dependent restoration times after a specified storage depletion. ReserveReturn first checks that the nominal load is sustainable and uses EclipseBuffer’s exact minimum phase-boundary states. From each possible disturbance phase it advances the reduced emergency load until reaching the first sustainable nominal boundary, depletion, or the chosen horizon. It respects power ratings, efficiency and capacity. A deficit is reported at the exact time storage reaches zero if the segment cannot be fully served.

The illustrative 55-minute sunlight/35-minute eclipse timing is from NASA technical record https://ntrs.nasa.gov/citations/20050192330 . All loads and capacities are illustrative, not hardware figures. At eclipse onset with 500,000 J usable the 600 W nominal load cannot continue for the full eclipse, but an 180 W emergency load preserves enough through the eclipse to return at the following illumination boundary (2,100 seconds). The model only allows switching to nominal load on a segment boundary. Not flight or control software.

Run `python -I -B reservereturn.py EXAMPLE.json`. An emergency load above the nominal limit exits 2. The independent test walks integer-energy trajectories and checks future survival explicitly rather than deriving circular deficit requirements.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
