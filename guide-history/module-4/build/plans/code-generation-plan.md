# Module 4: Code Generation Plan

## Implementation Steps for decide_claim()

### Step 1: Helper function - normalize vendor name
- [x] Create a helper function `_normalize_vendor(vendor: str) -> str` that:
  - Converts to lowercase
  - Collapses multiple whitespace characters to single spaces using `" ".join(vendor.split())`
  - Returns the normalized string
- [ ] Example: `_normalize_vendor("Cafe  Aroma ")` returns `"cafe aroma"`

### Step 2: Parse expense date and build duplicate detection set
- [x] Parse `claim["expense_date"]` from string "YYYY-MM-DD" to `datetime.date` using `datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()`
- [x] Build a set of `(normalized_vendor, date)` tuples from `earlier_claims`:
  - Iterate through `earlier_claims`
  - For each claim, normalize the vendor and extract the date
  - Add `(normalized_vendor, date_string)` to the set
- [ ] Store this as `earlier_set` for O(1) duplicate lookups

### Step 3: Check FIN-001 - Meal limit by grade
- [ ] Extract `grade = claim["grade"]` and `amount = claim["amount"]`
- [ ] Look up the limit: `limit = rules["meal_limit"].get(grade)`
- [ ] If `limit is None` (grade not in rules or empty):
  - Set `fin001_passed = False`
  - Set `fin001_checked` to describe the issue (e.g., "grade '{}' not found in meal limits")
- [ ] Else if `amount <= limit`:
  - Set `fin001_passed = True`
  - Set `fin001_checked` to describe the comparison (e.g., "₹{amount} against limit ₹{limit} for grade {grade}")
- [ ] Else (over limit):
  - Set `fin001_passed = False`
  - Set `fin001_checked` to describe the comparison
- [ ] Create check dict: `{"rule_id": "FIN-001", "name": "Meal limit for grade", "checked": fin001_checked, "passed": fin001_passed}`

### Step 4: Check FIN-003 - Submission deadline
- [ ] Calculate age in days: `age_days = (today - expense_date).days`
- [ ] Get max age: `max_age = rules["max_age_days"]`
- [ ] If `age_days <= max_age`:
  - Set `fin003_passed = True`
- [ ] Else:
  - Set `fin003_passed = False`
- [ ] Set `fin003_checked` to describe what was compared (e.g., "{age_days} days old, limit {max_age} days")
- [ ] Create check dict: `{"rule_id": "FIN-003", "name": "Submission deadline", "checked": fin003_checked, "passed": fin003_passed}`

### Step 5: Check FIN-008 - Duplicate claim
- [ ] Normalize the current claim's vendor: `normalized_vendor = _normalize_vendor(claim["vendor"])`
- [ ] Create the lookup key: `(normalized_vendor, claim["expense_date"])`
- [ ] Check if this key exists in `earlier_set`:
  - If yes: `fin008_passed = False` (duplicate found)
  - If no: `fin008_passed = True` (not a duplicate)
- [ ] Set `fin008_checked` to describe what was compared (e.g., "vendor '{vendor}' on {date} against N earlier claims")
- [ ] Create check dict: `{"rule_id": "FIN-008", "name": "Duplicate claim", "checked": fin008_checked, "passed": fin008_passed}`

### Step 6: Collect all checks in order
- [ ] Create `checks` list with the three check dicts in order: `[fin001_check, fin003_check, fin008_check]`

### Step 7: Determine decision and decided_by
- [ ] Check for hard refusals first (priority order):
  - If FIN-008 failed (duplicate): `decision = "refused"`, `decided_by = "FIN-008"`
  - Else if FIN-003 failed (deadline): `decision = "refused"`, `decided_by = "FIN-003"`
- [ ] If no hard refusal, check for manager review:
  - If FIN-001 failed (over limit or no limit for grade): `decision = "manager_review"`, `decided_by = ""`
- [ ] If all checks passed:
  - `decision = "approved"`, `decided_by = "AUTO-001"`
- [ ] Default fallback (should never reach this if logic is correct):
  - `decision = "manager_review"`, `decided_by = ""`

### Step 8: Return the result
- [ ] Return `{"decision": decision, "decided_by": decided_by, "checks": checks}`

### Step 9: Format and verify the implementation
- [ ] Add a helper comment at the top of the function summarizing the three rules
- [ ] Ensure proper error handling (though tests assume valid input)
- [ ] Check for proper indentation and code style
- [ ] Remove the `raise NotImplementedError(...)` line

### Step 10: Run unit tests
- [x] Run `uv run pytest tests/test_module4.py -v` and verify all 14 tests pass
- [ ] If any test fails, review the specific test case and fix the logic

### Step 11: Run full test suite
- [ ] Run `uv run pytest` to ensure no regressions in earlier modules
- [ ] All tests from modules 3a and 3b should still pass

### Step 12: Integration test
- [ ] Run `uv run ask.py --receipt receipts/RC-14.png --as E012`
- [ ] Verify the receipt is read correctly
- [ ] Run `uv run ask.py "Yes, file it" --as E012`
- [ ] Verify the response shows "Approved automatically (AUTO-001)"

### Step 13: Final check
- [ ] Run `uv run check.py` and verify all lines show PASS

## Technical Notes

**Vendor normalization details:**
- `" ".join(vendor.split())` handles multiple consecutive spaces, leading/trailing spaces, tabs, and newlines
- Example: `"  Cafe   Aroma\t"` becomes `"cafe aroma"`

**Date parsing:**
- Use `datetime.strptime(date_string, "%Y-%m-%d").date()` to parse "2026-12-07" into a date object
- This allows arithmetic like `(today - expense_date).days`

**Decision logic priority (from highest to lowest):**
1. FIN-008 duplicate → refused
2. FIN-003 deadline → refused
3. FIN-001 fail (over limit or no limit) → manager_review
4. All pass → approved

**Testing strategy:**
- Run tests after each major step to catch errors early
- Use `pytest -v` for verbose output showing which test failed
- Use `pytest -k test_name` to run a single test for debugging
