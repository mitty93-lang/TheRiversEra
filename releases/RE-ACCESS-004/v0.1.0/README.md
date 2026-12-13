# ChartTeller v0.1.0

**The Rivers Era · Accessibility · RE-ACCESS-004**

**In plain language.** If you publish a chart, ChartTeller helps make its
values understandable without seeing the picture. Give it the original
dated CSV and the units for each column. It returns a short chart label, a
longer facts-only description and a labeled data table you can include next
to the chart. Use it for a class report, a library dashboard, or a community
newsletter. The input stays on your computer.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Engineering About

ChartTeller processes ordered ISO dates and exact decimal values without
converting them to binary floats. It reports first and last observed values,
overall endpoint change, extrema including ties, and the largest adjacent
observed change. Empty cells are missing rather than zero. When an expected
cadence is supplied, irregular gaps are identified and are not treated as
adjacent steps. Series with different units remain separate. The HTML output
has language metadata, a descriptive caption, row and column headers, and
literal text labels. It runs without scripts, external assets or Internet access.

## Try it

Python 3.10+ is sufficient. Extract the ZIP and run:

```sh
python chartteller.py example.csv example-meta.json
python chartteller.py example.csv example-meta.json --format html > accessible-report.html
python chartteller.py example.csv example-meta.json --format json > chart-audit.json
python -m unittest -q
```

The example reports visits rising from 20 to 23 and reading time rising from
3.3 to 3.9 minutes. It counts one missing reading-time cell and one omitted date between Dec 2
and Dec 4 in the stated daily sequence, without filling either.
See the included [data table](example-report.html), [text example](example-description.txt)
and [exact JSON](EXAMPLE-RESULT.json).

## Input conventions

The first header is `date`; the other columns are unique series names.
Rows use strictly increasing `YYYY-MM-DD` dates. Use decimal numbers such as
`-0.3` or `23.50`, or leave a missing cell blank. Supply a title and an explicit
unit per series in the accompanying JSON. Optional `chart_type` is `line`,
`bar`, `area`, or `scatter`; omit it when the visual is not known.
Optional `expected_step_days` defines expected spacing. Without it the tool
cannot infer missing calendar dates.

Limits: 1 MB per input, 2,500 rows, and 16 series. ChartTeller cannot inspect a
chart image, validate its visual styling or know the author's main point.
Read its generated text against the actual chart and add any meaningful visual
context not encoded in the supplied data. It is not a WCAG conformance test.

## References

- [W3C WAI: describing complex images](https://www.w3.org/WAI/tutorials/images/complex/)
- [W3C WAI: accessible table captions and summaries](https://www.w3.org/WAI/tutorials/tables/caption-summary/)
- [Qualification details](TEST-RESULTS.txt)
