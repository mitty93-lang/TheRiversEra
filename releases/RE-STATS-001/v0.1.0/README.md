# SampleSlate v0.1.0

**The Rivers Era · Data literacy · RE-STATS-001**

**In plain language.** When you only have time to check some records,
SampleSlate helps you choose a repeatable sample while accounting for the
groups you care about. Give it a local roster with a record ID and group on
each row, a sample size and a seed. It reports how many records it selected
from each group and which IDs to review. Use it for a classroom sampling
exercise or review of public library records. It does not open, transmit or
modify the underlying records.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Engineering About

Without a minimum, SampleSlate allocates quotas in proportion to the size of
each group, rounding by largest remainder to meet the exact total.
With a minimum, it first reserves up to that many records in each group and
then apportions the remaining slots by each group's remaining capacity.
Reservations that exceed the sample budget are rejected; the tool does not
silently change the requested total. Equal remainders use the group label
as a stable tie-breaker.

Each group is drawn without replacement using a versioned seeded stream and
a partial Fisher-Yates shuffle. The report includes exact inclusion fractions
and reciprocal base weights for the stated within-group random-draw design.
A group allocated zero records is named explicitly and has no base weight.
The roster hash does not depend on row order. Preserve the roster and choose
the seed before looking at results if someone needs to audit the selection.

## Try it

Use Python 3.10+. Extract the package and run:

```sh
python sampleslate.py example.csv --size 7 --min-per-stratum 1 --seed 42
python sampleslate.py example.csv --size 7 --min-per-stratum 1 --seed 42 --allocation-only
python -m unittest -q
```

The first command selects seven distinct IDs from the illustrative 16-row
roster: four Central, two North and one South. The second omits IDs from its
output. See the [exact example report](EXAMPLE-RESULT.json).

## Input and scope

Supply UTF-8 CSV with the exact header `id,stratum`. IDs must be unique across
the whole roster. Both fields accept 1–80 ASCII letters, digits, periods,
underscores and hyphens, starting with a letter or digit. Limits: 4 MB,
50,000 records and 2,000 groups. Use neutral IDs rather than names when
exporting a shared report. A seed reproduces a particular draw; allocation
and weights do not correct coverage gaps or nonresponse.

## References

- [Statistics Canada: probability sampling](https://www150.statcan.gc.ca/n1/edu/power-pouvoir/ch13/prob/5214899-eng.htm)
- [Statistics Canada: stratified proportional allocation and selection fractions](https://www150.statcan.gc.ca/n1/pub/12-001-x/2015002/article/14229/01-eng.htm)
- [Package qualification](TEST-RESULTS.txt)
