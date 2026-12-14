# Module 4 audit trail

## Start, 2026-12-13T14:05:44Z
**Student said:** "uv run pytest tests/test_module4.py"
**Done:** Read the test file, found decide_claim is not yet implemented, checked the module checklist and handbook
**Decision:** Starting Module 4 workflow from the beginning

## Start (full prompt), 2026-12-13T14:08:12Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Received full module prompt, ready to begin Requirements stage
**Decision:** Moving to Requirements stage

## Requirements, 2026-12-13T14:21:28Z
**Student said:** "ive ansewred the questions"
**Done:** Read answers (all matched recommendations), wrote requirements.md with goal, 8 functional requirements, 3 guardrails, and test mapping
**Decision:** Requirements ready for approval

## Requirements approved, 2026-12-13T14:23:49Z
**Student said:** "next"
**Done:** Verified requirements against checklist (all 4 items PASS), requirements approved
**Decision:** Moving to Execution plan stage

## Execution plan, 2026-12-13T14:24:43Z
**Student said:** "next"
**Done:** Wrote execution-plan.md: only claim_rules.py changes, work order in 8 steps, validated against checklist (2 items PASS)
**Decision:** Execution plan approved, moving to Code generation plan stage

## Code generation plan, 2026-12-13T14:26:15Z
**Student said:** "next"
**Done:** Wrote code-generation-plan.md with 13 steps: normalize vendor, parse dates, three rule checks, decision logic, testing. Validated against checklist (3 items PASS)
**Decision:** Code generation plan approved, starting implementation

## Code and test run, 2026-12-13T14:45:00Z
**Student said:** "run the project uv main" (then verified server running)
**Done:** Implemented decide_claim() with all logic, ran tests: 11/11 module4 tests passed, check.py 8/8 passed, quick functional test passed (approved/AUTO-001), server running on port 8000
**Decision:** Code and test run complete, ready for Finish stage

## Finish, 2026-12-13T09:20:53Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 4: deciding a claim in code"."
**Done:** Updated guide-state.md and audit.md, preparing to stage files and check for keys before commit
**Decision:** Module 4 complete, ready to commit
