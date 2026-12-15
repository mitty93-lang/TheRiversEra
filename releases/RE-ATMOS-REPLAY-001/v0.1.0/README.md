# AtmosphereReplay v0.1.0

Compare saved heights with a nominal atmospheric reference, without mistaking the reference for present weather. Use it as an offline classroom or archive sanity check when pressure metadata needs a documented comparison.

Run `python3 -I -B atmospherereplay.py EXAMPLE.json` with a JSON array of geometric heights from 0 to 10,000 metres. Results distinguish geometric height from geopotential height and give nominal pressure in Pa and temperature in K. Invalid values exit 2 without JSON. The program does not infer actual atmospheric conditions, issue a forecast, or support navigation, equipment control or safety decisions.

The [U.S. Standard Atmosphere 1976, NOAA/NASA/USAF Table I](https://www.ngdc.noaa.gov/stp/space-weather/online-publications/miscellaneous/us-standard-atmosphere-1976/us-standard-atmosphere_st76-1562_noaa.pdf#page=70) gives 255.676 K and 540.48 hPa at 5,000 geometric metres. The calculation converts geometric to geopotential height, then applies the lower-troposphere lapse rate and standard hydrostatic profile. Independent midpoint integration checks 101 requested heights against the closed-form model. These are comparisons to the same standard model, not atmospheric observations.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT; model and tabulated reference separately credited.
