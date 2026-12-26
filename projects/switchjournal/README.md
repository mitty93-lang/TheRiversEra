# SwitchJournal

SwitchReview demonstrates revision-bound assistive drafting in one replay. SwitchJournal provides the durable, offline counterpart: stage a reviewed text proposal, explicitly confirm it by ID and expected revision, and undo a still-current applied change. Projects can reopen the SQLite file across processes. It stores only supplied text and reviewer commands; it neither captures signals nor executes the draft, and has no clinical assessment.

Run `python -I -B switchjournal.py demo.sqlite EXAMPLE.json` to create the independent example document. All commands are JSON objects with an op. Stage takes id, revision and text (a complete replacement candidate); confirm and undo take id and revision; read takes no additional fields. IDs are one-use. Staging prepares a candidate for independent confirmation. Each successful change increments the revision. Stale confirmation, misdirected undo and duplicate IDs fail without changing the document. SQLite acquires an immediate transaction before checking; concurrent approvals against the same revision cannot both apply. This is a local workflow; the database file and its text should stay under the user's local file permissions.

Reference: SwitchReview and W3C WCAG Error Prevention (All): https://www.w3.org/TR/WCAG22/#error-prevention-all . Included checks exercise 20 concurrent approval races and independent CLI process restart, undo, rejection and retained non-ASCII text. The negative fixture exits 2 without a result.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
