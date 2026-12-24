# LegendPrint Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. The Rivers Era, accessibility-oriented classroom presentation research.

Create a complete, printable fictional classroom category legend that is meaningful with no color. Each card has a unique letter, a human-readable label and description, plus an optional visual color cue shown as a swatch. The app measures the author's proposed swatch text color and both black/white alternatives using the original ContrastWeave native engine. It preserves the proposed measurement in a report and displays the stronger black/white ink on the generated card. Print styling deliberately makes the swatches black on white; the unique letter and descriptive label remain visible even when the printer suppresses backgrounds. The output is a complete local packet with a ready-to-open HTML document, exact inputs, detailed report and integrity manifest.

Existing ContrastWeave reviews declared foreground/background contrast pairs or differences between revisions; ChartTeller produces chart descriptions; SwitchDraft/ReadingChoice/TableTrail address explicit input. LegendPrint is a separate classroom artifact-authoring workflow, not another token audit, chart revision comparison or access-selection tool. No real learner data, external submissions, physical printing instructions or accessibility-compliance claim.

## Start

Extract the source ZIP to a writable local folder. Python 3.10+ standard library only. No account or network.

    python -B legendprint.py build EXAMPLE.json classroom.zip
    python -B legendprint.py verify EXAMPLE.json classroom.zip ACTUAL_SHA256

Use the digest printed by build for ACTUAL_SHA256. Extract classroom.zip and open cards.html locally in a browser. The resulting three cards show Paper leaves (A), Paper clouds (B) and Story pages (C). The first two proposed ink colors have weaker contrast; the generated swatch uses the stronger black/white alternative. Letter codes, headings and descriptions have black/white styling independent of swatch color. Use browser print preview for the printable legend. The supplied EXAMPLE-PACKET.zip is a ready-to-open output with SHA-256 c8ef4ec56353b79a48c710497dd959862a943a6c7dba49dc58f16ae689ba6b0d. No specific graphical browser or printer was qualified in this release; native tests parse actual HTML and style markup.

## Author your own legend

    {"schema":"rivers.legendprint.lesson.v1","title":"Toy classroom legend","cards":[{"code":"A","label":"Paper","description":"Invented paper category.","swatch":"#cccccc","proposed_ink":"#999999"},{"code":"B","label":"Story","description":"Invented story category.","swatch":"#333333","proposed_ink":"#eeeeee"}]}

Save as toy.json and run build toy.json toy.zip. The author does not need to pick usable swatch text colors beforehand. Proposed contrast is preserved and the chosen black/white ink is displayed, with exact text descriptions outside the swatch. For a new edition change the source and build a fresh filename. Previous output stays intact.

Root fields exactly schema,title,cards. Schema rivers.legendprint.lesson.v1. Title trimmed printable text of 1–120 code points. Cards list 2–8. Each card exactly code,label,description,swatch,proposed_ink. Code one unique uppercase letter A–H, label trimmed printable 1–60 code points unique case-insensitively, description trimmed printable 1–240 code points. Swatch/proposed ink are opaque six-digit #RRGGBB; alpha, CSS expressions, names, and invalid characters reject. Values normalized to lowercase. Labels remain literal HTML-escaped text even if they contain angle brackets. UTF-8 source <=32 KiB; duplicate keys, unknown fields and malformed data reject. Only invented classroom labels and colors.

## Measurement and printable result

Native ContrastWeave converts opaque sRGB channels to linear light under its established formula, computes relative luminance and ratio (lighter+0.05)/(darker+0.05). This compares declared colors against its 4.5:1 text reference; the report uses the original unrounded binary floating-point ratio for status. Displayed text shows two decimal places for readability, not a rounded decision. Each card records proposed ink, both black/white ratios, chosen maximal ratio (black on exact tie), and proposed/chosen pass status. The HTML swatch actually uses the selected ink; the rest of the page uses high-contrast black/white text. Letter-and-text identification is meaningful without color. Print CSS overrides swatch ink/background to black/white with the letter retained. Browser font/rendering, paper, assistive technology, visual perception and other accessibility criteria are outside the measured result. This is an educational color-pair comparison, not WCAG conformance certification.

## Packet and replay

The deterministic ZIP contains lesson.json (exact byte-for-byte source), report.json (canonical metadata and numerical values, source and engine SHA-256, software credit), cards.html (standalone static HTML with inline CSS only) and manifest.json (SHA-256 of the three payloads). No JavaScript, forms, external CSS, images, network links or active content. Build creates a fresh .zip filename exclusively. Verify accepts original lesson, packet file and trusted digest; it independently rebuilds the whole packet from exact source and compares bytes. An altered/re-pinned packet still fails exact replay. The digest is integrity evidence, not a signature. Exit 0 success, exit 2 malformed source/file/replay failure. Store locally; no transmission.

## Qualification and rights

    python -B -m unittest -v
    sha256sum -c SHA256SUMS
    python -OB package.py NEW.zip

Five integrated tests: independent 50-digit Decimal reference on 216 opaque swatch values and three inks each (648 ratio comparisons), exact chosen ink status and direction, actual standalone HTML parser checks text codes/labels and literal markup, exact example packet, malformed and CSS injection rejection, real CLI replay and repinned altered packet rejection, optimized mandatory-entry omission guard. Original ContrastWeave code and exact original v0.1.0 and v0.2.0 prior archives preserved. No real users, physical printing, screen reader, graphical browser or standards conformance qualification.

See PROVENANCE.md, NOTICE, MIT LICENSE and canonical LICENSE-SYNTHICSOFT-ATTRIBUTION.
