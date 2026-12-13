# Module 4: Execution Plan

## Files to Change

### 1. `claim_rules.py` (modify)
Replace the `NotImplementedError` stub in `decide_claim()` with the full implementation:
- Parse the expense_date string to a `datetime.date` object
- Build a set of normalized (vendor, date) pairs from earlier_claims for O(1) duplicate lookup
- Check FIN-001: meal limit by grade
- Check FIN-003: deadline (30 days passes, 31 days fails)
- Check FIN-008: duplicate (vendor and date match, case-insensitive, ignoring extra spaces)
- Determine decision and decided_by based on which checks passed/failed
- Return the structured result with decision, decided_by, and checks list

**Why only this file:** The module prompt says "Change only `claim_rules.py`" and the checklist confirms "Only `claim_rules.py` changes (plus any extra test file of your own)." All other files (`claim_decision.py`, `receipt_reader.py`, `handler.py`, etc.) are given and already work.

## Tests to Write

No new test files required. The locked test file `tests/test_module4.py` contains 14 tests that fully specify the behavior:
- Basic approval path (all rules pass)
- Edge cases (exactly at limit, 30 vs 31 days)
- Refusals (duplicate, late)
- Manager review (over limit, unknown grade)
- Rule priority (duplicate wins over deadline)
- Check structure validation

If additional tests are desired during development, they would go in a new file like `tests/test_claim_rules_extra.py`, but the 14 locked tests are sufficient.

## What We Will Not Do

**Not in scope for this module:**
- Modifying `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, or any other given files
- Adding AI calls, file reads, or database queries to `decide_claim()`
- Changing the function signature or return structure
- Modifying `tests/test_module4.py` (it's locked)
- Implementing receipt text analysis (that's already in `claim_decision.py` as a desk guardrail)
- Building a UI or API for the decision function (the desk already has this)

**Deferred considerations:**
- Performance optimization beyond the required set-based duplicate check (the current approach is already efficient)
- Additional validation of input data types (the tests assume correct input format)
- Logging or audit trail of decisions (would be added in the calling code, not in the pure function)

## Order of Work

1. **Implement helper logic:** vendor normalization and date parsing
2. **Build duplicate detection set** from earlier_claims
3. **Implement the three rule checks** (FIN-001, FIN-003, FIN-008)
4. **Implement decision logic** (determine decision and decided_by from check results)
5. **Run tests:** `uv run pytest tests/test_module4.py` to verify correctness
6. **Run full test suite:** `uv run pytest` to ensure no regressions
7. **Integration test:** `uv run ask.py --receipt receipts/RC-14.png --as E012` then confirm filing
8. **Final check:** `uv run check.py` to verify all checks pass

## Validation Strategy

Each step will be validated before moving to the next:
- After implementing vendor normalization: test with "Cafe  Aroma" and "CAFE AROMA"
- After date parsing: test with "2026-12-09" and "2026-11-09" 
- After each rule: run the specific tests for that rule
- After decision logic: run all 14 tests in test_module4.py
- After integration: verify the full flow through ask.py

This incremental approach catches errors early when they're easiest to fix.
