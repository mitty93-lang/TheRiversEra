# FolioLinks v0.1.0

Check whether a local ebook’s package document, resources and reading order connect before handing it to a review team or an archive. The report shows the reading-order resource paths rather than book content.

    python -I -B foliolinks.py EXAMPLE.epub

Python 3.10+; no dependencies or extraction. The example identifies one package, four manifest resources and three ordered chapters. A broken spine ID returns exit 2 and no partial JSON; use INVALID.epub to reproduce. The input examples are original demonstration publications, not excerpts from any commercial ebook.

Follows the central OCF inventory and package-link rules described by [W3C EPUB 3.3](https://www.w3.org/TR/epub-33/). This offline subset checks the first/stored exact mimetype entry, one package, local manifest links and spine ID references. It does not certify EPUB conformance, validate navigation/accessibility/content, parse local ZIP header extras, or support remote/encrypted assets, multiple renditions or other package encodings. Use EPUBCheck for full specification diagnostics.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.

## FolioLinks Review Studio v0.2.0

The complete local structural-review workflow adds numbered source revisions, positional spine comparison, per-occurrence review marks, durable inventory checks and independently verifiable metadata-only packets. The original v0.1.0 checker and archive remain intact.

- [Full v0.2.0 documentation](../../releases/RE-ARCHIVE-EPUB-001/v0.2.0/README.md)
- [Download exact ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/6c7af2d0f197b167932e6ac2dd3c1c5af2730876/releases/RE-ARCHIVE-EPUB-001/FolioLinks-Review-Studio-v0.2.0.zip)
- [Publication evidence](../../publication/foliolinks-review-studio-v0.2.0.json)
- [Original v0.1.0 documentation](../../releases/RE-ARCHIVE-EPUB-001/v0.1.0/README.md)

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. New first-party material carries LicenseRef-NULLIFY-Attribution-1.0; original MIT terms retained.
