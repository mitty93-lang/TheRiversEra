# RecallGarden v0.1.0

**The Rivers Era · Education · RE-LEARN-001**

**In plain language.** If you have a test coming up, RecallGarden turns a list
of topics and the minutes you actually have into a day-by-day review plan. Give
it the date you first studied each topic and the windows in which you want to
review it. It places as many reviews as fit and tells you which did not fit and
why. You can use it before a class exam or to plan practice for several lessons.
The planner does not read or write your calendar.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Engineering About

The CLI converts each available day into a count of fixed-length review slots.
Each review links only to days inside its declared window after learning and
before the due date. The exact solver first maximizes scheduled sessions, then
minimizes the total absolute shift from preferred dates. Different topics may
share a day up to that day's capacity. Review windows within one topic must
be chronological and nonoverlapping, preserving intended spacing. Research
motivates spreading reviews over days; the software optimizes the dates you
supply, not memory or exam outcomes.

## Run the example

```sh
python recallgarden.py example.json --strict
python -m unittest -q
```

Use Python 3.10+ without additional dependencies. In the example, both topics
target Dec 13, but only Geometry requires that date. The solver moves
Vocabulary to Dec 14 and schedules all four reviews with one total day of
shift. See [the exact output](EXAMPLE-RESULT.json).

## Input and output

- Set `as_of` and `minutes_per_review`. Then list each available date and its
  total minutes. A day with 30 minutes fits one 20-minute review.
- Enter each topic's `learned_on` and `due` dates. There is no review on the
  learning date or the due date. `after_days` is measured from `learned_on`; the
  review may move up to `flex_days` before or after that target.
- The result gives scheduled dates, review durations, unused capacity, and
  any missed or competing review windows. `--strict` exits 1 for a partial
  schedule; invalid input exits 2.

Limits: 200 review requests, 366 days, 512 KiB input. The app schedules calendar
days without choosing times of day or inferring priorities among tied schedules.

## Evidence

[Cepeda et al., *Spacing Effects in Learning*, Psychological Science (2008)](https://doi.org/10.1111/j.1467-9280.2008.02209.x)
measured how study spacing and the delay before a test interact. The findings
motivate using explicit review windows rather than an assumed universal interval.
[Qualification](TEST-RESULTS.txt) independently checks the optimization against
exhaustive schedules.

