# Requirement Verification Questions for Module 3a

Please answer each question below by filling in the [Answer]: line.

## Question 1: Tool inputs
The tool needs to know which employee is asking. How should the tool receive this information?

**Options:**
- A. The tool takes an `employee_id` parameter that the AI model fills in
- B. The tool takes no inputs at all and reads who is asking from the request's `_meta` (Recommended)
- C. The tool takes an optional `employee_id` parameter with a default value
- D. Other (please describe)

**Why I recommend B:** The AI model writes a tool's arguments. If the tool accepted an employee_id parameter, a cleverly worded message could trick the model into passing someone else's ID. Reading the asker from _meta (set by the system) prevents this security issue.

[Answer]:

---

## Question 2: Return data format
What fields should each expense claim contain in the JSON response?

**Options:**
- A. Only claim_id, amount, and status
- B. Every column from data/expense_claims.csv (Recommended)
- C. Only the fields mentioned in the prompt
- D. Other (please describe)

**Why I recommend B:** The tests verify that all fields are present. Including every column ensures completeness and matches what a real expense system would provide.

[Answer]:

---

## Question 3: Date format
How should dates be formatted in the response?

**Options:**
- A. Convert to Unix timestamps
- B. Keep as YYYY-MM-DD strings from the CSV file (Recommended)
- C. Convert to ISO 8601 with time (e.g., 2026-12-07T00:00:00Z)
- D. Other (please describe)

**Why I recommend B:** The data file uses YYYY-MM-DD, it's readable, and the test verifies this exact format.

[Answer]:

---

## Question 4: Sort order
"Newest first" - by which date field should claims be sorted?

**Options:**
- A. By submitted_on date (when the claim was filed)
- B. By expense_date (when the expense occurred) (Recommended)
- C. By claim_id
- D. Other (please describe)

**Why I recommend B:** When an employee asks "my last claim," they mean the most recent expense they incurred, not when they submitted the form. The expense_date is the meaningful chronological order.

[Answer]:

---

## Question 5: Empty fields
What should happen with empty fields like `decided_by` for pending claims?

**Options:**
- A. Omit the field from the JSON
- B. Return null
- C. Keep it as an empty string (Recommended)
- D. Other (please describe)

**Why I recommend C:** The CSV contains empty strings for pending claims, and the tests check that every field exists. Preserving empty values maintains data integrity.

[Answer]:

---

## Question 6: Missing asker error
What should the error message say when there is no asker_id in the request metadata?

**Options:**
- A. "Authentication required: unable to determine who is asking"
- B. "No asker_id in request metadata" (Recommended)
- C. "Missing required parameter"
- D. Other (please describe)

**Why I recommend B:** The test looks for the word "asker" in the error message. A clear message that includes "asker" will pass the test and be informative.

[Answer]:

---

## Question 7: Data loading strategy
Should the CSV file be loaded once at startup or read on every call?

**Options:**
- A. Load once at module initialization and cache in memory
- B. Read the file on every tool call (Recommended)
- C. Use a database instead
- D. Other (please describe)

**Why I recommend B:** The file is small (6 claims), so performance isn't a concern. Reading it each time means the tool always has current data, which is important for a real system where claims are added frequently.

[Answer]:

---

## Assumptions

Based on my reading of the code and tests, I am assuming:

1. **CSV parsing**: Python's csv.DictReader is appropriate for reading expense_claims.csv
2. **Error handling**: If the CSV file doesn't exist or can't be read, the tool should let the exception propagate rather than returning an empty list
3. **Employee validation**: An unknown employee_id (not in employees.csv) should return an empty list, not an error, as shown in test_an_unknown_employee_gets_no_claims
4. **Logging**: Log at INFO level when the tool is called, following the pattern of search_handbook
5. **Return type**: The tool returns a JSON string (using json.dumps), not a Python list, matching the search_handbook pattern

Please confirm these assumptions are correct, or let me know what should change.
