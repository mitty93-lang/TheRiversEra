# TagProvenance v0.1.0

TagProvenance helps localization teams, accessibility editors and digital catalogers review language tags before publishing them. It checks each tag against a saved authoritative registry, suggests registered replacements for deprecated subtags, and calls out casing, variant and reserved-range issues without rewriting source files.

```sh
python -B tagprovenance.py iana-selected.txt --file tags.txt
python -B -m unittest -v
```

Python 3.10+, standard library. Give the CLI a saved IANA language-subtag registry and individual tags or a local text list. It supports registered whole tags and a core profile of language, optional script/region, and variants. Extensions and extlangs are reported outside this profile rather than guessed. Private-use tags are reported without assigning private meanings. A missing row is reported relative to the supplied registry; the included excerpt is not a complete language registry. Review notes are not replacements unless the output explicitly contains a suggestion. This is an editorial tool, not full BCP 47 conformance or language inference.

**Benchmark.** The complete exact IANA snapshot dated 2026-11-30 and its bundled byte-preserved 1,941-byte subset produce identical results for all ten sample tags. It confirms `i-klingon → tlh`, `en-GB-oed → en-GB-oxendict` and `iw-IL → he-IL` using IANA preferred values. A separately executed Node Intl check matched the modern `he-IL`, `en-GB` and `zh-Hant-TW` cases. The full benchmark records source size and SHA-256 for both IANA (733,146 bytes) and RFC 5646 (208,592 bytes). You can reproduce the excerpt with `python -B project_iana.py language-subtag-registry`.

[IANA registry](https://www.iana.org/assignments/language-subtag-registry/language-subtag-registry) · [RFC 5646](https://www.rfc-editor.org/rfc/rfc5646.txt) · [W3C choosing language tags](https://www.w3.org/International/questions/qa-choosing-language-tags)

Software created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. IANA and IETF are credited for reference facts. See LICENSE and NOTICE.
