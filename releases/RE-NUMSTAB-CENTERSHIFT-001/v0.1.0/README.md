# CenterShift Cards Studio v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

Offline invented classroom study of how a declared affine arithmetic transformation changes exact means and sample variance. A teacher supplies number cards and an explicit scale and shift; learners fill before/after centered deviations, total squared deviations and sample variance. This is not fitting, inference, real measurements or a decision. Distinct from PartitionTiles variance decomposition by grouped subsets, PercentileCards rank and WeightStatus weighted blank arithmetic.

## Start
Python 3.9+ standard library. Extract:
```
python -B centershift.py build EXAMPLE.json lesson.zip
python -B centershift.py verify EXAMPLE.json lesson.zip <printed-sha256>
```
Fresh local output required; no overwrite. Replay rebuilds and compares all packet bytes to supplied source and expected checksum. Same Python/ZIP implementation recommended. No dependencies, networking or actual data.

## Input
Strict UTF-8 JSON up to64 KiB. Exact fields schema=rivers.centershift.lesson.v1, title printable trimmed1–120, cases list1–16. Each case has unique ASCII id (letter then lowercase letters/digits/hyphens,1–32), values list2–8, scale, shift. Exact integer or quoted signed integer/fraction (1–2 numerator digits and optional positive 1–2 digit denominator), magnitude≤20 for values, ≤8 scale/shift. Booleans, floats, duplicate/extra fields rejected. Invented values only.
```json
{"schema":"rivers.centershift.lesson.v1","title":"Invented arithmetic","cases":[{"id":"shift","values":[-2,1,4],"scale":1,"shift":3}]}
```

## Method and result
Original SpreadProof exact centering/variance arithmetic fragment retained: n list length; mean=sum/n; deviations=x−mean; moments=sum of squared deviations; sample variance=moments/(n−1). For declared m,b compute each new value m*x+b, independently calculate new summary, verify mean'=m*mean+b, deviations'=m*deviations and variance'=m²*variance. Example −2,1,4 shifted3 has mean1→4, variance9→9; negative scale doubles direction and multiplies variance by four for scale−2; scale0 makes all transformed values equal and variance0.
Packet contains lesson.json exact original, report.json, worksheet.txt unanswered, separate answer-key.txt and manifest.json four payload hashes. Report schema, title, credit, source_sha256, native_fragment_sha256 and ordered cases. Each case id, scale/shift exact strings, before/after (values, count, mean, centered, sum_squared_deviations, sample_variance) and verified mean/variance/centered identity booleans. All numerical output exact rational strings except count integer. Plain literal text does not render markup. No actual measurement, fitting, floating precision tuning, prediction, optimization or physical system.

Regular local input and verify files only, reject symlinks. Shared8 MiB packet ceiling before output creation. Exit0 success, exit2 invalid/mismatch. Retain source/packet/printed pin.

## Qualification and rights
`python -OB -m unittest -v test_centershift`: exact fragment/source pin, 2,250 independent exact before/after sample-variance checks from pairwise difference identity, exact means and centered terms, literal sample, malformed and actual replay. Original source/rights in PROVENANCE, MIT/NOTICE and canonical attribution preserved. No original loading, experimental datasets or analysis programme included.
