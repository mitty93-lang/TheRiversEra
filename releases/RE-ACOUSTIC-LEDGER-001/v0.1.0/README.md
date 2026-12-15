# AcousticLedger v0.1.0

Combine saved sound-level intervals while keeping unmeasured time visible. Each input row gives start second, end second, segment Leq in dB, and a common A/C/Z frequency weighting. The tool sums duration-weighted acoustic energy, reports observed Leq and coverage, and withholds full-period Leq whenever a gap remains. It does not treat a missing measurement as silence or silently average dB values.

Run `python3 -I -B acousticledger.py EXAMPLE.json`. Input is JSON containing `end_seconds` and `intervals` within [0,end_seconds]. Overlap, non-finite levels and mixed weighting are rejected with exit 2 and no JSON. All intervals must use compatible, already documented measurement settings; this tool does not analyze microphone signals, validate calibration or make exposure or compliance decisions.

The [FHWA Noise Measurement Handbook](https://www.fhwa.dot.gov/Environment/noise/measurement/handbook.cfm) defines Leq as equivalent mean acoustic energy. The authored analytical control uses two equal-duration intervals at 60 and 70 dB: energy mean (10^6 + 10^7)/2 gives 67.403627 dB. A final ten-second gap limits coverage to 2/3 and leaves full-period level unknown. Independent floating-point evaluation checked 81 unequal-duration combinations against the higher-precision implementation. Fixtures are calculations, not recordings.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
