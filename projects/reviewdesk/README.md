# ReviewDesk

ReviewDesk extends the public SwitchJournal assistive drafting programme with a local preview-and-approval workflow. It shows exactly which text a proposal would replace, escapes control characters in readable diff lines, and returns a content binding tied to the proposal ID and revision. The user explicitly approves that displayed revision with the binding. The tool never captures signals, runs draft code, sends data or writes into a source file. The SQLite transaction is history storage only.

Run `python -I -B reviewdesk.py EXAMPLE.json` for a disposable fixture. Real commands use `python -I -B reviewdesk.py local.sqlite operation.json`: init takes text, stage takes id/revision/text, preview takes id, approve takes id/revision/confirmation, undo takes id/revision, read takes no fields. Preview and staging prepare a candidate; explicit approval applies the edit. A binding is not a secret, signature or authentication factor; the local user and SQLite file remain the trust boundary. The unchanged SwitchJournal transaction rechecks revision at write, so even an intervening edit after preview cannot apply stale text. Keep the database and its local notes private.

Independent tests cover escaped controls, Unicode, newline-only edits, unchanged unapproved text, tampering, cross-target substitution, successful commit, rejection after replay, and undo without revival. Malformed approval intent exits 2. W3C design context: https://www.w3.org/TR/WCAG22/#error-prevention-all . No accessibility conformance claim.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC


## ReviewDesk Studio v0.2.0

Multi-document local revision application with guided two-switch review, persistent histories and exact export. [Documentation](../../releases/RE-ACCESS-REVIEWDESK-001/v0.2.0/README.md) · [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/90b123777bf3df0936023488177344dbb00d88c2/releases/RE-ACCESS-REVIEWDESK-001/ReviewDesk-Studio-v0.2.0.zip).

## ReviewDesk Studio Handoff v0.3.0

Deliberately selected current document snapshots can be packaged after exact content-bound review, verified offline, compared against a recipient's workspace or restored as a fresh editable workspace. Original Studio editing remains unchanged and local. [Documentation](../../releases/RE-ACCESS-REVIEWDESK-001/v0.3.0/README.md) · [ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/1fea0233030673bf8f82ec22d2003bc15728c69d/releases/RE-ACCESS-REVIEWDESK-001/ReviewDesk-Studio-Handoff-v0.3.0.zip) · [Release receipt](../../publication/reviewdesk-studio-handoff-v0.3.0.json).
