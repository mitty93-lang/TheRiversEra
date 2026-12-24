# Chronology Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. The Rivers Era, archival and metadata review programme.

Chronology Studio is a complete offline lesson for arranging fictional booklet editions with dates recorded at different precision. It converts year, month and day labels into exact sets of possible publication days; checks every pair for possible or required chronological relationships; produces example dates demonstrating each possible relation; and evaluates explicit editorial statements. It also gives a conservative reading order by grouping items according to definitely earlier relationships. Unlike ArchiveWindow's single-record date bounds or ArchiveCard's selected reading copy, it is a multi-record chronological reasoning worksheet. Fictional classroom material only; no investigation, personal records, real authorship or attribution conclusions.

## Installation and complete workflow

Extract to a writable local directory. Python 3.10+ standard library only. No external data, account or network.

    python -B chronology.py study EXAMPLE.json report.json
    python -B chronology.py verify report.json ACTUAL_SHA256

Replace ACTUAL_SHA256 with the digest printed by study. Use a fresh report filename. Open the resulting JSON in a text editor. The included EXAMPLE-REPORT.json is the expected complete result with SHA-256 9452e7f8b734481d4d7056a9035ce1027d19803150ef7b70cf4f7cb80bfe7aa1.

The supplied classroom collection contains four invented titles:
* Paper boats: year 2024 only.
* Paper gardens: February 2024 only.
* Paper clouds: leap day February 29, 2024.
* Paper stars: January 2025 only.

The first three have ambiguous or same-date possibilities, so appear in one reading layer. Paper stars is necessarily later than all three. A claim that Paper boats predates Paper gardens is possible but not required. Paper clouds definitely precedes Paper stars. The claim that Paper stars and Paper clouds share a date is excluded. Paper gardens cannot be after Paper clouds because February 29 is the last February date. All outcomes retain concrete date witnesses for every possible alternative.

## Author a lesson

Save UTF-8 JSON with exact structure:

    {"schema":"rivers.chronology.lesson.v1","title":"Toy booklets","records":[{"id":"item-a","title":"Paper moon","date":"2025-02"},{"id":"item-b","title":"Paper sun","date":"2025-03-01"}],"claims":[{"left":"item-a","right":"item-b","relation":"before"}]}

Run study toy.json toy-report.json. The claim is required by the given date fields: the latest February day is earlier than March 1. The chosen date witnesses do not identify the actual publication days.

Root exactly schema,title,records,claims. 2–24 records and 0–60 claims. Each record has exactly id,title,date; unique id item- plus a lowercase letter followed by up to 25 lowercase letters/digits/hyphens. Titles nonempty printable text, trimmed, at most 100 code points. Date is a single four-digit positive year, year-month or year-month-day, valid Gregorian calendar day where applicable. No open dates, uncertain suffixes, date ranges, durations, timestamps or invented precision. Each claim has exactly left,right,relation; both IDs exist and differ; relation before, same, after; repeated identical claim rejected. File strict UTF-8 <=64 KiB, duplicate JSON keys and malformed data reject.

A partial date represents one unknown day chosen from that calendar interval, not an event lasting every day in the interval. Every record date is treated as independent of the date of another record. This is a pairwise model: possible claims are not automatically compatible with one another as a group. A claim is not a historical finding or evidence of real publication priority.

## Reasoning and output

The original ArchiveWindow native calendar routine supplies exact inclusive earliest/latest dates. For records A=[a,b], B=[c,d], before is possible exactly when a<d, after exactly when b>c, same exactly when the two ranges share a day. A relation is required precisely when it is the only possible relation. The example witnesses use valid endpoints or a shared day. Every unordered pair is reported once in worksheet order: left/right IDs, feasible relations, required relation or null, and concrete date-pair witnesses. Editorial claims are evaluated independently in their declared orientation with required/possible/excluded outcome, matching witness if feasible, and alternative witnesses. The worksheet does not change source dates.

The definite-before graph includes only pairs whose sole possible relationship is strict before, oriented earlier to later. Reading layers repeatedly list all remaining records with no predecessor still remaining. An alphabetical order inside each layer is merely presentation order. Across different layers there may also be incomparable records; only the explicit edges certify ordering. Same-date certainty is not a strict edge.

The canonical report contains original input bytes in base64, exact SHA-256 of source and preserved engine code, record windows, all pair witnesses, definite-before edges, reading layers, claims and credit. The exact report is exclusively written after full validation. Verify requires its separately retained trusted SHA-256 pin and reconstructs it from the exact embedded source bytes. Altered report content fails deterministic replay even when the altered digest is supplied. A digest is an integrity reference, not a signature. Keep all output local; only invented classroom content is intended. Exit 0 success, exit 2 malformed input, file error or failed replay.

## Qualification and source rights

    python -B -m unittest -v
    sha256sum -c SHA256SUMS
    python -OB package.py NEW.zip

Five integrated tests: all 256 ordered combinations of 16 date precision labels, 1,646,089 independent calendar-day assignment comparisons including leap years and year/month boundaries, every returned witness checked, example claim and layer outcomes, invalid inputs, actual CLI and tampered repinned output rejection, optimized packaging omission guard. The original ArchiveWindow date parser and two exact historical archives are included. No real archive, person, legal claim or device qualification.

See PROVENANCE.md, NOTICE, MIT LICENSE and canonical LICENSE-SYNTHICSOFT-ATTRIBUTION.
