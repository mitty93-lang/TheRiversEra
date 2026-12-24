# OutlineCraft Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. The Rivers Era, classroom accessibility and document structure programme.

Create a pair of local fictional teaching lesson pages with explicit heading-level repairs, inspect their actual heading structure and open the corrected reading page with a nested, keyboard-linkable contents list. Specify each section's identifier, heading, paragraphs and original heading level, then deliberately name the levels to change. The native OutlineProof engine compares the real generated before/after HTML heading structures; the final page retains original text and section order while exposing the corrected hierarchy. The complete local packet includes both pages, exact original source, structural report, nested navigation tree and digest manifest. Unlike OutlineProof's existing review of arbitrary static HTML, OutlineCraft authors a controlled lesson and explicitly applies selected structural repairs. Unlike BookletForge or LegendPrint, the user-facing task is heading hierarchy correction and nested section navigation, not EPUB or color-card creation.

Only invented classroom prose. No external webpages, scripts, links outside the file, personal records, inferred corrections or automated publishing.

## Start

Extract into a writable directory. Python 3.10+ standard library. No internet or account.

    python -B outlinecraft.py build EXAMPLE.json lesson.zip
    python -B outlinecraft.py verify EXAMPLE.json lesson.zip ACTUAL_SHA256

Use the digest printed by build. Extract lesson.zip and open before.html and after.html in a local browser. The example packet EXAMPLE-PACKET.zip has SHA-256 f2ea8efe465d67ea961fecb1f85668382f4d51bed7035372b9121621ef3e1e91. The before document has three downward heading level skips. The declared corrections make Paper garden level 2, Paper leaves level 3 and Story ending level 3, while Invented story stays level 2. The native audit reports three warnings before and zero after. The corrected table of contents nests Paper leaves under Paper garden and Story ending under Invented story. All original paragraph and title strings stay literal and unchanged. Select a link to jump to its identified section; the skip link targets the main reading region. No specific browser keyboard or assistive-device interaction was qualified in this release.

## Author your own lesson

    {"schema":"rivers.outlinecraft.lesson.v1","title":"Toy reading lesson","sections":[{"id":"section-one","heading":"First topic","level":3,"paragraphs":["Invented prose."]},{"id":"section-two","heading":"Related detail","level":4,"paragraphs":["More invented prose."]}],"repairs":[{"id":"section-one","level":2},{"id":"section-two","level":3}]}

Save as toy.json, then build toy.json toy.zip. The title is always the single top-level heading. Section order stays exactly as authored. The author specifies heading repairs explicitly; the program rejects a corrected hierarchy still containing any downward skip instead of guessing the desired parent. It cannot accept no-op repairs or a duplicate/unknown repair ID. If the initial outline is already valid, use an empty repairs list. A new lesson source and fresh ZIP create a new edition without changing prior results.

Root fields schema,title,sections,repairs only, schema rivers.outlinecraft.lesson.v1. Title trimmed printable nonblank <=120 code points. 1–24 sections; exact fields id,heading,level,paragraphs. Unique section- IDs followed by a lowercase letter and up to 25 lowercase letters/digits/hyphens. Heading trimmed printable nonblank <=120; level integer 2–6 (booleans not allowed); 1–8 trimmed printable nonblank paragraphs <=1,000 characters each. Put each paragraph in its own list entry. Repairs list <=24 exact objects id,level, each naming an existing unique section and a changed integer heading level 2–6. Strict UTF-8 source <=64 KiB, duplicate fields, malformed text, invalid levels or path-like IDs reject. All text escaped literally into generated markup.

## Structure and navigation

The before HTML contains original heading levels and flat link contents. The after HTML contains explicit repaired levels and nested link contents. A heading at a numerically greater level attaches to the nearest earlier lower-level section; a new heading of equal or lower level closes preceding nested levels. The fixed top-level title contains all sections. The algorithm requires starting section level 2 and no downward jump greater than one. A heading can return several levels upward to begin a broader subsequent section. The nested contents reflect this relationship. Each link fragment is generated solely from a validated unique section ID. The title and paragraphs preserve original order and text, including literal angle brackets/ampersands; no interpreted markup or real external hyperlinks. Skip link points to main with tabindex=-1. CSS is fixed, inline, with visible focus outline; print styling hides navigation. No script or network resource.

Native OutlineProof examines the actual before and after page bytes for visible headings, native heading levels, empty labels and skipped downward levels. The report retains both complete audits, exact source/engine digests, explicitly changed heading levels and the nested navigation tree. A completed corrected document has exactly one H1, all expected heading entries and zero native warnings. This is a bounded structural exercise, not general HTML repair, screen-reader validation or WCAG compliance.

## Packet and replay

The deterministic ZIP contains lesson.json exact source, before.html, after.html, report.json and manifest.json with SHA-256 of the four payloads. Build writes a fresh .zip output exclusively. Verify reads a regular local packet <=1 MiB, checks the trusted supplied digest, rebuilds from exact source, and compares every byte. An altered/re-pinned output still fails replay. A digest is an integrity reference, not a signature. Exit 0 completed; exit 2 malformed lesson, uncorrected hierarchy, file error or replay failure. All input/output local; no real data.

## Qualification and rights

    python -B -m unittest -v
    (cd upstream && python -B -m unittest -v)
    sha256sum -c SHA256SUMS
    python -OB package.py NEW.zip

Five integrated and seven unchanged original tests. Independent actual HTML parser checks all 14 valid four-section level patterns within levels 2–5, 56 content heading and ancestry checks, exact original paragraph preservation, literal escaping and no script, actual example and native before/after warnings, malformed repairs, native CLI replay and altered/re-pinned packet rejection, no overwrite and optimized mandatory-entry omission guard. Original OutlineProof complete source recovered, original manifest verified and original deterministic package rebuilt to canonical digest. Source rights and original benchmark metadata retained; no third-party webpage fetched for new product. No graphical browser or assistive technology qualification.

See PROVENANCE.md, NOTICE, MIT LICENSE and canonical LICENSE-SYNTHICSOFT-ATTRIBUTION.
