# OutlineProof v0.1.0

OutlineProof helps web editors see what changed in a page's heading structure before handing it to a screen reader tester. It lists headings from local HTML, supplies source locations, and points to skipped descendant levels, empty heading candidates and ARIA names that need review.

```sh
python -B outlineproof.py sample-after.html --before sample-before.html
python -B -m unittest -v
```

Python 3.10+ and no dependencies for the main CLI. Supply a UTF-8 static HTML file and, optionally, a previous version. JSON gives file checksums, native and explicit ARIA heading levels, review notes, and before/after counts. It skips explicitly hidden or inert markup, includes basic inline image alt text and leaves referenced accessible names to manual review. It does not run page scripts, calculate CSS visibility, resolve referenced names, recreate a browser accessibility tree or establish WCAG compliance. Moving up from a subsection skips no required level; multiple level-one headings are counted rather than automatically failed.

**Primary benchmark.** The W3C WAI [before](https://www.w3.org/WAI/demos/bad/before/news) and [after](https://www.w3.org/WAI/demos/bad/after/news) News demo files contain respectively 1 and 11 native headings. The CLI and an independent libxml2 DOM parser agreed on their exact heading levels. This result shows why a small number of warnings alone does not establish accessibility: the inaccessible example has only one genuine heading and no skipped level to report. `OFFICIAL-BENCHMARK.json` contains both source byte hashes and level sequences; W3C pages are not republished. The original Town Library fixtures are packaged to test static comparison without the internet. To reproduce the official benchmark, save the two source files as HTML and run `python -B benchmark_w3c.py before.html after.html` with lxml installed.

[W3C WAI heading guidance](https://www.w3.org/WAI/tutorials/page-structure/headings/) · [W3C preliminary accessibility checks](https://www.w3.org/WAI/test-evaluate/preliminary/)

Software created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
