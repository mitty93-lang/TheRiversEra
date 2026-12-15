# BetaStorage v0.1.0

Connect SunLedger-style circular orbit geometry with the verified EclipseBuffer storage model. Sweep civil research scenarios to see how altitude and Sun angle affect eclipse length, feasibility limits, and the energy-storage reserve required for persistent service.

    python -I -B betastorage.py EXAMPLE.json

Input cases are [altitude_km,beta_deg] from 150 to 2,000 km and −90 to +90 degrees. Put declared generator watts in sunlit_w; storage uses the EclipseBuffer trial load, reserve, capacity, efficiency, and power limits. For each case see the critical angle for continuous sunlight, exact discrete segment durations, maximum grid load and the next limiting condition. A spherical Earth, circular orbit, parallel rays, binary hard shadow, and fixed sunlit power are used. Period rounds to nearest ms and shadow rounds upward to a whole ms; output storage bounds apply to those discretized inputs. No trajectory or operational control is computed.

Source: [NASA/JPL Earth GM](https://ssd.jpl.nasa.gov/astro_par.html), [NASA Earth reference radius](https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html), and [NASA 55/35-minute historical orbit planning reference](https://ntrs.nasa.gov/citations/20050192330). SunLedger independently published about 36.11 minutes eclipse at 400 km and beta zero. This release adds direct ray-intersection timing comparisons and carries the input through the actual prior EclipseBuffer model; the included _eclipsebuffer.py is byte-identical to the earlier published implementation. The power assumptions in the example are illustrative. No mission, hardware or qualification claim is made.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
