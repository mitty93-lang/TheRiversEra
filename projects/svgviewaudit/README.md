# SVGViewAudit v0.1.0

Check an SVG's declared viewport before handing the graphic to another application. The tool reports exact CSS-pixel dimensions, viewport scale and translation, and whether the declared fit leaves blank space or extends content past the viewport. It reads root attributes offline using static, read-only inspection, with scripts and resource fetching excluded.

Run `python3 -I -B svgviewaudit.py EXAMPLE.svg`. Root width and height must use absolute CSS units or user units, with a positive viewBox. Relative sizes, stylesheets detected in the file, malformed markup and XML document types are rejected with exit 2 and no JSON. The declared calculation does not simulate external CSS, clipping, referenced resources, or layout of descendants.

The [W3C SVG 2 viewport transformation](https://www.w3.org/TR/SVG/coords.html#ComputingAViewportsTransform) determines scaling and placement. The independent authored control uses a 2in × 25.4mm viewport, or 192 × 96 CSS px, and a 96 × 96 viewBox starting at (10,20); default centered fit gives translation (38,−20). The orientation oracle checks 72 alignments and size combinations by mapping the requested attachment point and testing the applicable fit inequalities.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
