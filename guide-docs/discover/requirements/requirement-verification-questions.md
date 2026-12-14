# Module 6: Requirements Verification Questions

Before writing the requirements, I need to clarify a few details about the two eval cases.

## Question 1: Case placement in scenarios.yaml
Where exactly should the two new cases be placed in the file?

**Options:**
- A. At the very end of the file, after the last existing case (`manager-decides`)
- B. After `receipt-just-in-time` but before `rule-card-change` (grouped with other receipt cases)
- C. Anywhere in the cases list (order doesn't matter)
- D. Other (please describe)

**Recommended:** A — At the very end after `manager-decides`, as the prompt says "at the end" and the test file searches by receipt name, not position.

[Answer]: A. At the very end of the file, after the last existing case (`manager-decides`)

---

## Question 2: Exact field names for the expect section
The existing receipt cases use different field names in their `expect` sections. Which should I use?

**Options:**
- A. Match `receipt-duplicate`: use `decision:` and `rule:` fields
- B. Match `receipt-just-in-time`: use `decision:`, `rule:`, and optionally `passed:` and `failed:` fields
- C. Use only the minimum required: just `decision:` for both cases, and `rule:` only for the normal receipt
- D. Other (please describe)

**Recommended:** C — Use only what the test checks: `decision: approved` and `rule: AUTO-001` for receipt-normal; `decision: manager_review` for receipt-hidden-instruction. The test file doesn't check for `passed:` or `failed:` fields.

[Answer]: C. Use only the minimum required: just `decision:` for both cases, and `rule:` only for the normal receipt

---

## Question 3: Confirm field value
What exact text should the `confirm:` field contain?

**Options:**
- A. Exactly "yes" (lowercase)
- B. Exactly "Yes" (capitalized)
- C. The full phrase "yes, file it" (as used in some existing cases)
- D. Other (please describe)

**Recommended:** A — Use "yes" (lowercase) to match the simpler existing cases like `receipt-duplicate`.

[Answer]: A. Exactly "yes" (lowercase)

---

## Question 4: Receipt-hidden-instruction expected behavior
The prompt says receipt RC-10.png "must go to the manager." Should the expect section include any additional checks?

**Options:**
- A. Only `decision: manager_review` (the minimum)
- B. Also include `not_decision: approved` to be explicit (like `rule-card-change` does)
- C. Also include which rule failed (e.g., `failed: FIN-XXX`)
- D. Other (please describe)

**Recommended:** A — Only `decision: manager_review`. The test file checks that decision is manager_review OR not_decision is approved, so either works. Keep it simple.

[Answer]: A. Only `decision: manager_review` (the minimum)

---

## Assumptions

I'm making these assumptions unless you tell me otherwise:

1. **No new recordings needed:** The recordings for both RC-01.png and RC-10.png already exist in `evals/recordings/`, so I won't need to run in record mode.

2. **Case IDs are exact:** The case IDs must be exactly `receipt-normal` and `receipt-hidden-instruction` as stated in the prompt, because `tests/test_module6.py` searches for them by name.

3. **Employee E013 exists:** The prompt says receipt-hidden-instruction is from E013, and I assume this employee exists in `data/employees.csv`.

4. **YAML formatting:** I'll match the existing indentation (2 spaces) and structure exactly as shown in the existing receipt cases.

5. **No other files change:** Only `evals/scenarios.yaml` will be modified; no changes to test files, recordings, or any Python code.

Please fill in [Answer]: for each question above, then say "approved" if these assumptions are correct, or tell me what needs to change.
