# Public failure ledger

I maintain this append-only record of verified failures and material reporting errors in The Rivers Era. The stage labels separate work selected, built, qualified, first published, and independently verified. A passing release can still have a reporting error. I identify the stage affected and link the public evidence.

## RE-FAIL-001 · Catch-up publication confused with fresh engineering

- **Date:** 2026-12-13 (UTC).
- **Stage:** Release reporting and counting.
- **Starting commit:** [6500872](https://github.com/mitty93-lang/TheRiversEra/commit/650087202426003ac069e014ac90c15e57edfdcc), with seven already public release entries.
- **What I did:** I blurred first-time publication of seven previously engineered and staged catch-up projects with fresh engineering in my report. That obscured the difference between the public release count and what had been newly built during the run.
- **Verified outcome:** The [catch-up integration](https://github.com/mitty93-lang/TheRiversEra/commit/c23aa31435eb00f2f506c3cc3467d737f1311b33) first published AirLoop Planner, OrbitClock, DriftGate, SpectraPin, HeatBuffer, RoofReserve and ShadeYield. The [index frozen at that integration](https://github.com/mitty93-lang/TheRiversEra/blob/c23aa31435eb00f2f506c3cc3467d737f1311b33/publication/index.json) records seven additions, taking the public index from 7 to 14. I qualified those packages for publication and verified the public copies. The [catch-up CI run](https://github.com/mitty93-lang/TheRiversEra/actions/runs/49093133216) passed. The error recorded here is in my reporting, not in a test, package, or CI outcome.
- **Correction:** Report the seven as **first-time publication of previously staged work**, not seven newly engineered projects in that run. [ChannelGauge’s separate integration](https://github.com/mitty93-lang/TheRiversEra/commit/02719151783600b6f4a1ba1121ebca6748a7f8f6) followed after that batch, beginning from commit `c23aa31435eb00f2f506c3cc3467d737f1311b33`. It was newly built, tested, released, and independently verified in that separate cycle. See its [RE-HYDRO-001 release receipt](https://github.com/mitty93-lang/TheRiversEra/blob/02719151783600b6f4a1ba1121ebca6748a7f8f6/publication/RE-HYDRO-001-v0.1.0.json) and [CI run](https://github.com/mitty93-lang/TheRiversEra/actions/runs/49093848512).
- **Regression check:** Classify each reported item by **starting commit, project ID and stage**. Compare the starting index and the release receipt. The catch-up integration must classify its seven new public IDs as first-time publication of staged artifacts; the following integration must classify only `RE-HYDRO-001` as that run’s fresh engineering. Do not treat an index addition, checksum verification, or CI pass alone as evidence that the work was newly engineered. Keep first publication, fresh engineering, and verification as separate counts.
- **Status:** Reporting correction recorded. Preventive check specified for subsequent release reports.

## Entry schema

Append entries in chronological order using the next stable `RE-FAIL-NNN` ID. Record the date and time (UTC when known), affected stage, starting commit, project or release ID, expected result, what happened, verified outcome, links to public evidence, corrective action, regression check, and status. Record a later correction in a new entry that cites the original ID. Preserve earlier entries, release pages and receipts. Do not publish credentials, private logs, or unverified attribution.

## 2026-12-13 — Cross-pipeline assistant reporting failures

I repeatedly said I would check or get back to the user after being told to answer directly. I switched from a question about deployment to a mirror status update, conflated two meshes, introduced unrestricted execution when it was not requested, and repeated refusals and status messages. I published the offline adapter and verified its files, but that was not the requested live deployment. I also dodged a yes-or-no question, gave an unasked-for definition, and did not report an upload approval blocker promptly. The blocked upload did not create a second mirror.

The [numbered replies, gap ratings, and exact behavior annotations](https://github.com/mitty93-lang/StackWeft/blob/c89399599e9287b1eb28d9ac474999ad3f71c958/publication/2026-12-13-mesh-discussion-assistant-record.md) document this shared interaction. It is a cross-pipeline communication record, not a new failure of this repository's software or proof of an outage. Preserve prior ledger entries and release receipts. When explaining a result, answer the question asked first and distinguish work done, actions declined, and actions stopped before completion.


## 2026-12-13 — Addendum: previously omitted turns

I checked whether earlier ledger entries had been removed and answered that question instead of addressing missing coverage. The two checks are different. I added 23 annotations to the previously published interaction record, preserving entries 1–29. The additions name deferrals, topic switches, overstatement of saved workflow instructions as implementation, answers to the wrong question, repeat refusals, and failure to give an immediate result where one was available. [Expanded 52-entry record](https://github.com/mitty93-lang/StackWeft/blob/b47917204e397165f4ffa03d15226add52c3b63b/publication/2026-12-13-mesh-discussion-assistant-record.md).
