# GradeLens v0.1.0

**The Rivers Era · Education · RE-LEARN-002**

**In plain language.** GradeLens shows where your current class grade comes
from and what score you need on one upcoming assignment to hit your goal.
Give it your syllabus's category weights, earned and possible points, and
each assignment's status. It reports the calculation category by category
without treating excused work as a zero. Your file stays on your computer.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Engineering About

The tool adds earned points and possible points within each category, then
combines the category percentages by weight. A category without a counted
assignment is excluded from the active weight total. All arithmetic uses
rational numbers; rounded percentages are display values only. The target
solver re-evaluates the grade with the chosen assignment at zero and full
points, solves the exact break-even score, and rounds that score upward
to a usable increment. It separately tests whether the requested grade is
even reachable. This is a planning calculator, not a gradebook integration.

## Try it

Use Python 3.10+. Extract the ZIP and run:

```sh
python gradelens.py example.json --summary
python gradelens.py example.json
python -m unittest -q
```

The included example reproduces the published weighted arithmetic: with
scores of 75% and 98% in the two active groups, the current grade is 91.4286%.
With the third group included at a score of zero, the projection is 64%.
Scoring 87/100 in that group produces 90.1% overall.

## Input policy

- Weights are percentages summing to exactly 100. Categories aggregate
  total points rather than averaging assignment percentages.
- Status `graded` requires `points`. Status `missing` counts as zero;
  `ungraded` is excluded from the current grade but counted as zero in
  the alternative scenario. `excused` is excluded from both views.
- Add `target` with an ungraded assignment ID and desired overall
  percentage. See both outcomes when other ungraded work is excluded or
  assumed zero. `score_places` specifies the allowed score precision used
  for the upward rounding. If the upward-rounded score would exceed the
  assignment's maximum, the result shows the exact threshold instead.
- Up to 40 categories, 2,000 assignments and 512 KiB of UTF-8 JSON.
  This release does not implement extra credit, dropped grade rules,
  multiple grading periods, late penalties or final letter-grade cutoffs.

## Evidence

The [Instructure Canvas assignment-weight guide](https://community.instructure.com/zh/instructure/kb/articles/660669-how-do-i-weight-the-final-course-grade-based-on-assignment-groups)
provides the worked inputs and describes weighting only active groups.
GradeLens implements the subset above, not every Canvas option.
See [exact output](EXAMPLE-RESULT.json) and [qualification](TEST-RESULTS.txt).

