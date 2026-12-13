# Module 4: Requirements for decide_claim()

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved automatically, refused, or needs manager review. The decision must be made in pure Python code with no AI calls, file access, or database queries, so it cannot be manipulated by text on a receipt that tries to give instructions to an AI model.

## Functional Requirements

### FR1: Apply three financial rules in order
The function must check three rules for every claim and record the result of each check:
- **FIN-001 Meal limit:** Amount must be at or under the grade's meal limit (Grade 1: ₹1,500; Grade 2: ₹2,000; Grade 3: ₹2,500)
- **FIN-003 Submission deadline:** Expense date must be at most 30 days old (30 days passes, 31 days fails)
- **FIN-008 Duplicate claim:** Vendor and date must not match any earlier claim from this employee (case-insensitive, ignoring extra spaces)

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved` verifies all three checks appear in the result with `passed=True`, and `test_each_check_says_what_was_compared` confirms each check records what was compared.

### FR2: Return structured decision with checks
The function must return a dict with:
- `decision`: one of "approved", "refused", or "manager_review"
- `decided_by`: rule ID (e.g., "AUTO-001", "FIN-003") or empty string for manager_review
- `checks`: list of dicts, each with `rule_id`, `name`, `checked` (string describing what was compared), and `passed` (boolean)

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved` verifies the structure and that checks list all three rules.

### FR3: Refuse duplicates with FIN-008
A claim is a duplicate if an earlier claim from the same employee has the same vendor and expense date. Vendor comparison must ignore case and collapse multiple spaces to single spaces ("Cafe  Aroma" matches "CAFE AROMA"). When a duplicate is detected, return `decision="refused"` and `decided_by="FIN-008"`.

**Test:** `test_a_duplicate_is_refused_by_fin_008` verifies duplicate detection with normalized vendor names, and `test_same_vendor_on_another_day_is_not_a_duplicate` confirms different dates don't match.

### FR4: Refuse late claims with FIN-003
If the expense date is more than 30 days before today (31 days or older), return `decision="refused"` and `decided_by="FIN-003"`. Date arithmetic must use `datetime.date` objects, not string comparison.

**Test:** `test_thirty_days_old_passes` verifies exactly 30 days passes, and `test_thirty_one_days_old_is_refused_by_fin_003` confirms 31 days fails with FIN-003.

### FR5: Handle over-limit claims
If the amount exceeds the meal limit for the employee's grade, the FIN-001 check fails, and the claim goes to `decision="manager_review"` with `decided_by=""` (empty string).

**Test:** `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` verifies ₹2,501 for grade 3 (limit ₹2,500) goes to manager_review, and `test_the_limit_depends_on_the_grade` confirms limits vary by grade.

### FR6: Handle unknown or missing grades
If the employee's grade is not in the rules dict or is empty/None, the claim cannot be verified as fine, so it goes to `decision="manager_review"` with `decided_by=""`.

**Test:** `test_no_known_limit_for_the_grade_goes_to_the_manager` verifies grade="" goes to manager_review.

### FR7: Prioritize refusals over manager review
When multiple rules fail, hard refusals (FIN-003, FIN-008) take precedence over soft failures (over limit, unknown grade). Among refusals, FIN-008 (duplicate) wins over FIN-003 (deadline).

**Test:** `test_a_duplicate_wins_over_the_deadline` verifies a claim that is both duplicate and late is refused by FIN-008, not FIN-003.

### FR8: Approve only when all checks pass
Return `decision="approved"` and `decided_by="AUTO-001"` only if all three rule checks pass. Any failure (over limit, late, duplicate, unknown grade) must result in either "refused" or "manager_review".

**Test:** `test_exactly_at_the_meal_limit_passes` verifies a claim at exactly the limit is approved.

## Guardrails

### G1: Pure function with no side effects
The function must not make AI calls, read files, query databases, or access the system clock. All inputs arrive as function arguments. This guarantees the decision is based only on the claim data and rules, never on manipulated text from a receipt.

**Enforcement:** Function signature accepts only `claim`, `rules`, `earlier_claims`, and `today` as arguments. The implementation uses only these inputs and Python's standard library for date parsing and string manipulation.

**Test:** All tests in `test_module4.py` pass synthetic data with no external dependencies, proving the function is pure.

### G2: Efficient duplicate detection
Duplicates must be detected with a set (or dict) of `(normalized_vendor, date)` pairs built once from `earlier_claims`, not by looping through the list for each check. This keeps the algorithm O(1) per claim check, not O(n).

**Enforcement:** Build the set once at the start of the function. Each duplicate check is a single `in` lookup.

**Test:** All tests pass, including those with earlier claims, demonstrating correct duplicate detection.

### G3: Conservative approval policy
The function must follow the principle "anything not clearly fine goes to manager review, never to approval." Unknown grades, over-limit amounts, and any ambiguous situation must route to a human, not auto-approve.

**Enforcement:** The decision logic checks for explicit pass conditions (amount <= limit, grade in rules, all checks pass). Anything else defaults to manager_review.

**Test:** `test_no_known_limit_for_the_grade_goes_to_the_manager` and `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` verify conservative routing.

## How Each Requirement Will Be Tested

| Requirement | Test Method | Expected Result |
|-------------|-------------|-----------------|
| FR1: Three rules | `test_a_claim_that_passes_all_three_rules_is_approved` | All three checks present with `passed=True` |
| FR2: Return structure | `test_a_claim_that_passes_all_three_rules_is_approved` | Dict has `decision`, `decided_by`, and `checks` list |
| FR3: Duplicates | `test_a_duplicate_is_refused_by_fin_008` | `decision="refused"`, `decided_by="FIN-008"` |
| FR4: Deadline | `test_thirty_one_days_old_is_refused_by_fin_003` | 31 days → `decision="refused"`, `decided_by="FIN-003"` |
| FR5: Over limit | `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` | ₹2,501 → `decision="manager_review"` |
| FR6: Unknown grade | `test_no_known_limit_for_the_grade_goes_to_the_manager` | grade="" → `decision="manager_review"` |
| FR7: Refusal priority | `test_a_duplicate_wins_over_the_deadline` | Duplicate + late → `decided_by="FIN-008"` |
| FR8: Approve only when all pass | `test_exactly_at_the_meal_limit_passes` | ₹2,500 for grade 3 → `decision="approved"` |
| G1: Pure function | All tests in `test_module4.py` | Tests pass with no external dependencies |
| G2: Efficient duplicates | Tests with `earlier_claims` parameter | Correct results with any size of earlier claims list |
| G3: Conservative policy | `test_no_known_limit_for_the_grade_goes_to_the_manager` | Unknown data → manager_review, not approved |

Final verification: `uv run pytest tests/test_module4.py` must show all tests passed, and `uv run pytest` must pass all earlier modules' tests (the change is isolated to `claim_rules.py`).
