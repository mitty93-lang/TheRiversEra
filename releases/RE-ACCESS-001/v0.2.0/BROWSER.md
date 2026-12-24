# SwitchDraft offline browser interface
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

Open switchdraft.html directly from disk. The single-page interface displays
the current draft, highlighted scan action, worded status, undo/redo counts
and separately approved text. Focus the panel and use Enter to advance and
Space to select, or use the two buttons. Repeated key-down events are ignored.
Tab remains available to leave the panel. The page uses no server, tracking,
network dependencies, biosignals, global input capture or expression execution.
Approval requires entering review and separately selecting the visible text.
Closing or quitting without approval leaves no approved output. The earlier
Python CLI remains the durable save/resume path; browser drafts are in memory.

    python -B -m unittest -v test_browser_fixture test_switch_resume test_switch_history

The exact embedded script was executed in a synthetic DOM fixture and compared
with the independent existing Python state machine across 5,144 input events.
A deterministic session produced approved text 98 * 7, and quit left no
approved output. Six tests passed, including the existing save/resume and
history tests. Native UI launch failed before page load because the installed
Chromium executable was missing; the real browser layout, assistive technology,
focus navigation and device qualification remain pending. The included native
Playwright acceptance test can be run when a supported Chromium is installed.
This is a private candidate, not independent release approval.
Parent private ZIP SHA-256 e09bfcee395d7ee11f2d0803c7ad82a477f24ac7484ea9ddd69effbd6023f7ac.
