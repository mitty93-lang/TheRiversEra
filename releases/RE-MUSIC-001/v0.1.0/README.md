# TemperLab v0.1.0

TemperLab shows how closely different tunings match the intervals you care about. Give it a list of exact frequency ratios and a set of equal divisions of the octave. It computes the closest step in each tuning, names the resulting frequency, shows sharp or flat error in cents, and ranks the systems by their worst mismatch.

It is a reproducible worksheet for music educators, composers, tuning-system researchers and synth developers. It generates neither audio nor hardware commands, and it does not say which tuning sounds better. The ranking reflects the supplied intervals at equal weight, not all music.

## Run

Python 3.10+; no third-party packages or Internet access needed. Supply a CSV with columns `label,numerator,denominator`, an optional reference frequency, and desired division counts.

```sh
python temperlab.py example.csv --divisions 12 19 31
python -m unittest -v
python package.py /tmp/TemperLab.zip
```

For an input ratio r, the target in cents is 1200 × log₂(r). For N steps per octave the nearest step is round(N × log₂(r)), allowing signed steps and ratios beyond one octave. The error is the tempered minus the exact cents value. Rank by least worst absolute error, then least RMS error, then by the smaller number of octave divisions. Frequency is the reference multiplied by the target or achieved ratio. JSON values print to nine decimal places; the underlying computation uses 55-digit decimal precision.

## Benchmarks and example

- [The MIDI Association tuning standard](https://midi.org/community/midi-specifications/the-midi-tuning-standard) ties note 69 / A4 in 12-tone equal temperament to 440 Hz; the worksheet returns exact anchor and octave values, 220, 440, and 880 Hz.
- The [UNSW musical acoustics group](https://www.phys.unsw.edu.au/jw/musFAQ.html) describes the pure fifth as 3:2. In 12-tone equal temperament, its closest step is seven, nearly 1.955 cents flat.
- [UNSW's worked major-third example](https://www.phys.unsw.edu.au/jw/tartini-temperament.html) gives the pure 5:4 third above 880 Hz as 1100 Hz, almost 9 Hz below the equal-tempered third. The worksheet calculates 8.731 Hz and 13.686 cents.
- Independent enumeration across five or more systems checks chosen steps. Octave, inversion and reference-frequency scaling controls test separate properties.

For the included list, 31 divisions rank ahead of 19 and 12; different intervals can change the ranking. The MIT-licensed source lets readers audit the formula, validate a target scale, and extend the workflow.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
