# ReadingChoice Studio v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. The Rivers Era, explicit keyboard-input accessibility research programme.

ReadingChoice is a complete offline two-switch classroom reading workbook. A lesson author supplies short invented passages, questions and multiple-choice response options. A reader uses just two keyboard actions to move between passages, select or clear a response, revisit earlier responses and deliberately approve a local response record. Save and resume retain the exact lesson and prior response decisions. No response scoring, profiling, timed testing, physical assistive device or neural input is involved.

The existing SwitchDraft Text Studio addresses composition and editing of free-form text; ReviewDesk addresses document approval, and SwitchReview addresses synthetic input calibration. ReadingChoice is a separate structured reading-and-response task: the content is read-only; the selected responses are editable independently. It reuses the exact original SwitchDraft text safety, canonical JSON and digest routines.

## Installation and use

Extract to a writable local folder. Python 3.10+, standard library only. No internet, service or accounts. Substitute py -3 on Windows.

    python -B readingchoice.py --lesson EXAMPLE.json --output approved.json

Enter on an empty line advances the current menu option. Space followed by Enter selects the displayed option. Each screen is a JSON text record on standard error containing the lesson title, passage, question, selected response, current menu option, and complete response list during review. The output digest is printed to standard output only after explicit approval. Text is escaped to prevent embedded terminal control sequences. These two explicit actions do not infer intent from signals. Screen-reader compatibility and real switch hardware have not been qualified.

The default option is choose response. Select to open the response list; advance among choices, or select Return without change. Selecting a response returns to the current section. Next and Previous section wrap around the lesson. Clear response deliberately resets that section. Review all displays every response, including unanswered questions. The default review action is Return to reading. Advance once to Approve visible responses, then select. Approval is tied to the complete visible response data. Cancel session or Quit closes without creating an approved record; EOF also creates no output. An unanswered response stays null, never invented. No score or grading inference is produced.

### Supplied example

First section asks what students placed on a wall. Select the initial Choose response, then select the first choice, A leaf. Advance once and select Next section. Select Choose response, advance once and select The illustration. Advance four times and select Review all. Review both entries, advance once and select Approve visible responses. A fresh approved.json and its SHA-256 are produced. Exact example switch input is supplied in EXAMPLE-SWITCHES.txt:

    python -B readingchoice.py --lesson EXAMPLE.json --output example-approved.json < EXAMPLE-SWITCHES.txt
    sha256sum example-approved.json

### Save and resume

    python -B readingchoice.py --lesson EXAMPLE.json --checkpoint reading-draft.json --output approved.json

Choose Save draft (the sixth section option). This writes a fresh private checkpoint, prints its digest on standard error and exits without approving responses. Store the pin separately.

    python -B readingchoice.py --resume reading-draft.json --pin CHECKPOINT_SHA256 --checkpoint next-draft.json --output approved.json

The exact source lesson and complete recorded explicit input events are reconstructed and replayed. All event history must be valid and canonical; the supplied digest must match. The recovered section is unapproved; a pending choice or review menu returns safely to reading, with those return actions recorded in the history. Do not resume by typing the literal placeholder pin. No silent update or overwrite; each output filename must be new. At most 10,000 explicit input actions are accepted per session/history, including recorded resume return actions.

## Lesson file creation

Write a UTF-8 JSON file with this exact structure:

    {"schema":"rivers.readingchoice.lesson.v1","title":"Example","sections":[{"id":"section-paper","heading":"Paper story","passage":"A child folded a paper square.","question":"What was folded?","choices":["Paper","A chair"]}]}

Root fields are schema, title, sections. Title length 1–100 code points. 1–12 sections, each with unique section- prefixed lowercase identifier (a lowercase letter followed by up to 25 lowercase letters/digits/hyphens), heading 1–100, passage 1–1,200, question 1–250, and 2–6 distinct choices 1–200 code points. Text must not be empty or only whitespace; line feed and tab are supported. Other control characters, bidi overrides/isolates and unpaired surrogates reject. Source maximum 65,536 bytes. Duplicate fields and unsupported numeric constants reject. Use fictional lesson content only. The author must create their own questions and responses; the workbook does not generate content.

## Output, recovery and privacy

Approved JSON includes exact lesson bytes in base64, lesson digest, author credit and one response record per original section in order. Each record has the original identifier, zero-based choice index or null, exact choice string or null. It does not include learner identity or scores. Canonical ASCII JSON preserves Unicode unambiguously. Checkpoint JSON records exact lesson bytes, digest, and each explicit action; SHA-256 detects changes against a separately retained trusted pin. These are not signatures or privacy encryption. Keep local artifacts in the trusted classroom environment and use fresh destinations. Exit 0 indicates an ordinary completed/cancelled/save session; exit 2 indicates malformed input, invalid keyboard action, exceeded limits or file errors; only explicit approval creates an approved output. No external transmission.

## Native qualification

    python -B -m unittest -v
    sha256sum -c SHA256SUMS
    python -OB package.py NEW.zip

Four integrated native tests: exact independent transition oracle explores every reachable state of the supplied two-section, three-choice example (512 states, 896 transitions), validates a reviewed response and unapproved checkpoint recovery, exercises actual native subprocess selection/approval, save/resume, EOF and no-overwrite, and rejects malformed/untrusted input. No real hardware, clinical, neurological or standards conformance claim.

The original SwitchDraft v0.3.0 package and exact native textdraft.py are preserved. See PROVENANCE.md and NOTICE. The canonical first-party attribution license is included unchanged.
