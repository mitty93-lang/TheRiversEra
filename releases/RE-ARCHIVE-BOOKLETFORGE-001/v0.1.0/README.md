# BookletForge Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. The Rivers Era, media and publication checks programme.

Create a small fictional classroom reading booklet as a real local EPUB file from plain text. Declare the chapters and their desired reading order, build a deterministic EPUB container with chapter text, navigation table of contents and package/spine metadata, and verify exact replay from the original lesson. The output is a complete standalone reading artifact that can be opened in an EPUB reader. The existing FolioLinks reviews package/reading order in a supplied EPUB and FolioLinks Review Studio compares versions; BookletForge creates a new plain-text booklet and checks its package using the unchanged native FolioLinks parser. Unlike ArchiveCard or ReadingChoice, this is authoring and producing a portable readable document, not an archive metadata or response selection exercise.

Only invented classroom text is intended. No external links, media, scripting, remote resources, real personal records, signing, sharing or publication. The program never opens arbitrary input EPUBs.

## Installation and use

Extract the source ZIP into a writable local folder. Python 3.10+ with standard library only. No dependencies, network or account. Substitute py -3 if needed.

    python -B bookletforge.py build EXAMPLE.json classroom.epub
    python -B bookletforge.py verify EXAMPLE.json classroom.epub ACTUAL_SHA256

Replace ACTUAL_SHA256 with the digest printed by build. The supplied EXAMPLE.epub is an actual sample book with SHA-256 5d975c34b1b0ae3f0a42c9a10f9164be4f2bc45b6c72face0475b3016d43e747. Open your newly built EPUB in an offline EPUB reader. The local qualification checks XML structures and text independently; a specific graphical reader or full EPUBCheck validation has not been performed.

The sample includes three original fictional paper-garden chapters. Source storage order differs from the declared reading order: Paper clouds, Paper leaves, An invented story. The final story contains literal symbols A & B < C; XML escaping retains the text without treating it as markup. The navigation file presents the same order as the package spine. To create another edition, save a new lesson or revise its chapter order and build into a new filename. Previous editions remain unchanged.

## Author a booklet

    {"schema":"rivers.bookletforge.lesson.v1","title":"My classroom booklet","chapters":[{"id":"chapter-one","heading":"First story","paragraphs":["This is a fictional sentence."]}],"order":["chapter-one"]}

Save as toy.json and run build toy.json toy.epub. The root object must have exactly schema,title,chapters,order. Schema rivers.bookletforge.lesson.v1. Title and chapter heading are nonblank printable text <=120 code points. Chapter IDs are unique, chapter- followed by a lowercase letter and up to 25 lowercase letters/digits/hyphens. 1–12 chapter objects with exact fields id,heading,paragraphs. Each has 1–12 nonblank printable paragraph strings, <=1,500 code points each. All text is interpreted literally; provide each paragraph separately rather than embedding line breaks. The order list must contain every chapter ID exactly once. Input strict UTF-8 <=64 KiB; duplicate fields, path-like IDs, control characters, surrogates, malformed JSON and incomplete/duplicate orders reject. Book language metadata is English; use English classroom material. No author identity field is collected.

## Output format and exact replay

The output contains the exact uncompressed first mimetype member, META-INF/container.xml, EPUB/book.opf containing identifier and English-language metadata, EPUB/nav.xhtml with linked TOC and one escaped XHTML file per chapter. A source SHA-256-based identifier ties generated book metadata to the exact original lesson bytes. The software credit appears in the description metadata, not as a claim of authorship of the supplied text. Every ZIP entry uses a deterministic timestamp; package modified timestamp 2000-01-01 is a fixed reproducibility marker, not a real creation date. Manifest lists every chapter and navigation resource. Reading order is determined by the explicit spine and TOC, not by ZIP filename order. There are no scripts, stylesheets, embedded media, external links or extra files.

The unchanged native FolioLinks audit verifies the generated EPUB's stored first mimetype, container and package resolution, file references and explicit spine order before output. The integrated independent test then parses actual chapter XHTML and navigation across all declared order permutations and checks text equality, XML-safe literal text and exact member sets. This is a bounded text-only EPUB3 profile rather than full format conformance or reader interoperability qualification.

Build exclusively creates a fresh .epub output after validation and native check; verify reads a regular local EPUB <=1 MiB, checks the separately retained trusted digest, rebuilds exact output from the original lesson and compares every byte. Changing source whitespace changes its embedded identifier and resulting digest. Changed or repinned output does not pass replay. Keep input and output local. Digest is integrity reference, not a signature. Exit 0 success, exit 2 invalid source, file error or verification failure. No publishing or real private content.

## Tests and provenance

    python -B -m unittest -v
    sha256sum -c SHA256SUMS
    python -OB package.py NEW.zip

Five integrated tests: all 24 orders of four invented chapters, 96 independent chapter content comparisons, exact XML navigation/spine/mimetype/member set, escaped literal markup, deterministic byte generation, example replay, malformed source/duplicate ordering, native CLI no-overwrite and repinned altered EPUB rejection, optimized packaging omission guard. Original FolioLinks structural parser, exact v0.1.0 and v0.2.0 parent archives retained unchanged. Prior source and original rights are preserved. No graphical reader or full validator qualification.

See PROVENANCE.md, NOTICE, MIT LICENSE and canonical LICENSE-SYNTHICSOFT-ATTRIBUTION.
