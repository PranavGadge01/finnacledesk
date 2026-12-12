# Requirement Verification Questions - Module 2

## Question 1: Rule text boundaries
When splitting the handbook into rules, a rule's text runs from the end of its heading to the start of the next heading. If the handbook has content between rules (like section headers "## Expense rules"), should this content be:

A. Ignored completely (not included in any rule's text)  
B. Included in the previous rule's text  
C. Included in the next rule's text  
D. Other (please describe)

**Recommended:** A - Ignored completely  
**Reason:** Section headers are organizational structure, not rule content. Each rule should contain only its own paragraph.

[Answer]:A. Ignored completely (not included in any rule's text)

---

## Question 2: Score calculation edge cases
The score is defined as "1 minus the cosine distance", kept between 0 and 1. If Chroma returns a distance outside the expected range (e.g., negative or greater than 2), should we:

A. Clamp the score strictly to [0, 1] (score = max(0, min(1, 1 - distance)))  
B. Trust Chroma's distance is always valid and just compute 1 - distance  
C. Raise an error if distance is out of valid range  
D. Other (please describe)

**Recommended:** A - Clamp to [0, 1]  
**Reason:** Defensive programming ensures the score is always valid, even if Chroma's output has floating-point rounding issues.

[Answer]:A. Clamp the score strictly to [0, 1] (score = max(0, min(1, 1 - distance)))  

---

## Question 3: Rule ID extraction order
When extracting rule IDs from the reply, if a rule ID appears multiple times (e.g., "FIN-001 covers meals (see FIN-001 again)"), should we:

A. Include it only once at its first position  
B. Include it multiple times in the order found  
C. Include it only once at its last position  
D. Other (please describe)

**Recommended:** A - Only once at first position  
**Reason:** The docstring says "in the order the reply first names them", which means first occurrence only.

[Answer]:A. Include each rule ID only once, at its first occurrence.

---

## Question 4: Whitespace handling in rule text
When extracting a rule's text, the docstring says "with spaces trimmed". Should we:

A. Strip leading/trailing whitespace only (strip())  
B. Normalize all internal whitespace to single spaces as well  
C. Remove all blank lines within the text  
D. Other (please describe)

**Recommended:** A - Strip leading/trailing only  
**Reason:** Keep the text as close to original as possible, just remove edges. Blank lines within a rule's content are meaningful structure.

[Answer]:A. Strip leading/trailing whitespace only (strip())

---

## Question 5: Empty search results
If Chroma returns fewer than TOP_K results (or zero results), should we:

A. Return whatever Chroma found (could be 0 to TOP_K-1 items)  
B. Raise an error  
C. Pad the results with empty passages  
D. Other (please describe)

**Recommended:** A - Return whatever was found  
**Reason:** Some questions might not match any rule well. The handler already handles empty passages gracefully.

[Answer]:A. Return whatever Chroma found (could be 0 to TOP_K-1 items)

---

## Question 6: Case sensitivity in rule ID matching
When matching rule IDs in the reply against the passages, should matching be:

A. Case-sensitive (FIN-001 matches FIN-001 only)  
B. Case-insensitive (fin-001 matches FIN-001)  
C. Case-insensitive but preserve the handbook's format in output  
D. Other (please describe)

**Recommended:** A - Case-sensitive  
**Reason:** The RULE_ID pattern and all examples use uppercase. Gemini should return properly formatted IDs. Case-insensitive matching could allow malformed IDs through.

[Answer]:A. Case-sensitive (FIN-001 matches FIN-001 only)

---

## Assumptions

Based on the module prompt and existing code, I am making these assumptions unless you say otherwise:

1. **The handbook format is stable:** All rules follow the pattern `### **FIN-NNN Title**` or similar with capital letters, hyphen, three digits.

2. **Chroma is properly initialized:** The `open_collection()` and `embed_question()` functions are correct and we use them as-is.

3. **One passage per rule:** Each rule gets exactly one entry in the index, using its `full_content` as the document text.

4. **TOP_K is sufficient:** Returning 5 passages is enough for Gemini to answer most questions well.

5. **No duplicate rule IDs:** The handbook has no two rules with the same ID, so each ID in the passages list is unique.

6. **Gemini receives full rule text:** When a rule is found, its complete text (not truncated) goes to Gemini.

Please confirm these assumptions are correct, or let me know what needs to change.
