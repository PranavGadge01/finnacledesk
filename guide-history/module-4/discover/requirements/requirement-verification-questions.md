# Module 4: Requirement Verification Questions

## Question 1: Rule execution order and early exit
When checking the three rules (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicate), should we:

**A.** Check all three rules every time and record all results, then decide based on the combined outcome  
**B.** Stop as soon as one rule fails (early exit), so a duplicate never checks the deadline  
**C.** Always run FIN-001 and FIN-003, but skip FIN-008 if either of those failed  
**D.** Other (please describe)

**Recommended: A** — The tests show that all three checks appear in the result, and test_a_duplicate_wins_over_the_deadline suggests both rules run but FIN-008 takes precedence in the decision.

[Answer]: **A.** Check all three rules every time and record all results, then decide based on the combined outcome

---

## Question 2: Vendor normalization for duplicate detection
When comparing vendors to detect duplicates, "Cafe  Aroma" (extra spaces) should match "CAFE AROMA" (capitals). Should we:

**A.** Convert to lowercase and collapse all whitespace to single spaces: "cafe aroma"  
**B.** Remove all whitespace entirely: "cafearoma"  
**C.** Use a fuzzy matching algorithm to handle typos  
**D.** Other (please describe)

**Recommended: A** — The docstring says "ignoring capitals and extra spaces", which suggests normalizing case and collapsing consecutive spaces, not removing spaces entirely (which would match "Cafe Aroma" with "Cafea Roma").

[Answer]: **A.** Convert to lowercase and collapse all whitespace to single spaces: "cafe aroma"

---

## Question 3: Multiple rule failures
When multiple rules fail (for example, a claim that is both over the limit AND past the deadline), which decision should we return?

**A.** "refused" with the first rule that failed (FIN-001)  
**B.** "manager_review" because it's over the limit  
**C.** Check if any failure is a hard refusal (FIN-003 or FIN-008), and prefer those over soft failures (FIN-001)  
**D.** Other (please describe)

**Recommended: C** — The docstring says refusals are FIN-003 (deadline) and FIN-008 (duplicate), while over-limit goes to manager_review. Test test_a_duplicate_wins_over_the_deadline confirms FIN-008 takes precedence over FIN-003.

[Answer]: **C.** Check if any failure is a hard refusal (FIN-003 or FIN-008), and prefer those over soft failures (FIN-001)

---

## Question 4: Meal limit when grade has no limit
If an employee's grade is "4" but the rules dict only has limits for grades "1", "2", and "3", should we:

**A.** Approve it (assume unlimited for unknown grades)  
**B.** Send to manager_review (not clearly fine)  
**C.** Refuse it (no policy for this grade)  
**D.** Other (please describe)

**Recommended: B** — The docstring states "anything not clearly fine goes to manager_review" and test_no_known_limit_for_the_grade_goes_to_the_manager confirms this.

[Answer]: **B.** Send to manager_review (not clearly fine)

---

## Question 5: Empty or missing grade
If the employee's grade is an empty string "" or None, should we:

**A.** Treat it as grade "1" (most restrictive)  
**B.** Send to manager_review (grade unknown, not clearly fine)  
**C.** Refuse the claim  
**D.** Other (please describe)

**Recommended: B** — The test test_no_known_limit_for_the_grade_goes_to_the_manager passes grade="" and expects manager_review. Unknown data means we can't determine if it's fine.

[Answer]: **B.** Send to manager_review (grade unknown, not clearly fine

---

## Question 6: Date comparison for the deadline rule
The docstring says "30 days passes, 31 fails". If today is 2026-12-09 and the expense_date is 2026-11-09, that's exactly 30 days. Should we:

**A.** Calculate (today - expense_date).days and check if it's <= 30  
**B.** Calculate (today - expense_date).days and check if it's < 31  
**C.** Use a different calculation method  
**D.** Other (please describe)

**Recommended: A or B (both equivalent)** — Test test_thirty_days_old_passes confirms 2026-11-09 passes on 2026-12-09 (30 days), and test_thirty_one_days_old_is_refused_by_fin_003 confirms 2026-11-08 fails (31 days).

[Answer]: A or B

---

## Assumptions

Based on the code, tests, and docstring, I'm making these assumptions:

1. **Date formats:** The `expense_date` field in the claim dict is a string "YYYY-MM-DD", and `today` is a `datetime.date` object. We'll parse the string to compare dates properly.

2. **Amount is numeric:** The `amount` field in the claim is a number (int or float), not a string, since the tests pass raw numbers like `1200` and `2501`.

3. **Earlier claims structure:** Each dict in `earlier_claims` has at least `vendor` and `expense_date` fields (both strings), which is what FIN-008 needs.

4. **Check structure:** Each check dict must have `rule_id`, `name`, `checked` (a string describing what was compared), and `passed` (boolean).

5. **Decision priority:** FIN-008 (duplicate) > FIN-003 (deadline) > manager_review (over limit or no limit) > approved (all pass). Refusals always win over manager_review.

6. **Rule names:** Based on the handbook, the full names are approximately:
   - FIN-001: "Meal limit for grade"
   - FIN-003: "Submission deadline"
   - FIN-008: "Duplicate claim"

Please review these assumptions and let me know if any need correction.
