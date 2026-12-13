# PageNest v0.1.0

**The Rivers Era · Publishing and education · RE-LAYOUT-001**

**In plain language.** If you are laying out a folded booklet, PageNest shows
which numbered pages belong on the left and right of each sheet. Enter a page
count and, for a longer publication, the size of each folded section. The tool
returns a sheet-by-sheet plan, shows where blanks go, and can check a hand-built
layout before you use it. Try it for a class booklet, zine, or community program.
It does not read your document or send anything to a printer.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Engineering About

One folded 2-up sheet holds four logical page positions. PageNest pairs the
outermost pages on the first spread, then works inward. It tracks front and
back placement separately for each numbered sheet, ordered outermost to
innermost inside each signature (a section folded separately). Right binding
mirrors left/right placement on both sides. Use no signature limit for a single
nested booklet; when you split signatures, fold each one on its own and gather
them in numerical order. The default tail policy pads only to the next complete
sheet. A full tail pads to the requested signature size.

Left and right describe each side viewed upright as a separate spread.
The plan does not choose a printer's duplex settings, rotate pages, compose PDF,
or calculate paper thickness, margins, bleed, creep or trim.

## Try it

Python 3.10+ is enough. Extract and run:

```sh
python pagenest.py plan 22 --signature-pages 16
python pagenest.py plan 22 --signature-pages 16 --format csv
python pagenest.py audit 22 --signature-pages 16 --layout sample-layout.csv
python -m unittest -q
```

The example uses six sheets in two signatures with two blank page positions.
The first outside spread pairs 16 on the left and 1 on the right; its reverse
pairs 2 on the left and 15 on the right. Use `--binding right` when page one
belongs on the left side of the outside spread.

## Audit your layout

The audit accepts UTF-8 CSV with `signature,sheet,side,left,right` columns.
Number signatures from one and restart sheet numbering within each signature.
Use `front` or `back` and leave a page cell empty for a blank. Order does not
matter; duplicate rows for a given side are invalid. Each mismatch identifies
its sheet, expected pair and actual pair. Exit codes: 0 match, 1 differences,
2 invalid input. Up to 10,000 logical pages, configurable signature sizes of
4–128 pages divisible by four, and at most 1 MB in an audit CSV.

## Evidence

- [Adobe: booklet types and four-position padding](https://helpx.adobe.com/indesign/desktop/print/print-booklets/booklet-types.html)
- [Adobe InDesign reference: 16-page spread and binding direction](https://helpx.adobe.com/content/dam/help/en/pdf/indesign_reference.pdf#page=591)
- [Example layout](sample-layout.csv), [exact plan](EXAMPLE-RESULT.json), and [qualification](TEST-RESULTS.txt).
