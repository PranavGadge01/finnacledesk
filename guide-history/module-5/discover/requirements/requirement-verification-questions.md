# Module 5: Requirement Verification Questions

## Questions

### 1. Token expiry boundary condition
When a token's expiry timestamp exactly equals `now`, should it be considered expired or still valid?

**Options:**
A. Expired (now >= expiry means expired)  
B. Still valid (only now > expiry means expired)  
C. Either is acceptable  
D. Other (please describe)

**Recommended:** A - The test `test_an_expired_link_is_refused` checks that a token with expiry=NOW is expired, so "at or after" means expired.

[Answer]: 

---

### 2. Invalid token outcomes for check_token
When `check_token()` finds a malformed token (wrong number of parts, non-hex signature, non-numeric expiry, wrong decision word, wrong claim ID format), what should it return?

**Options:**
A. ("invalid", "", "") - empty strings for claim_id and decision  
B. ("invalid", <parsed_claim_id>, <parsed_decision>) - return whatever was parsed  
C. Raise an exception  
D. Other (please describe)

**Recommended:** A - The docstring says "For 'invalid', return '' for claim_id and decision" and the test confirms this.

[Answer]: 

---

### 3. Claim ID validation in check_token
Should `check_token()` validate that the claim_id part matches the pattern "EXP-" followed by digits?

**Options:**
A. Yes, validate the format and return "invalid" if it doesn't match  
B. No, accept any claim_id string as long as the token structure is correct  
C. Validate only that it's not empty  
D. Other (please describe)

**Recommended:** A - The test `test_a_badly_formed_token_is_refused` and the docstring note "claim IDs look like EXP-0035" suggest validation is expected.

[Answer]: 

---

### 4. Decision word validation
Which decision words should be accepted in a token?

**Options:**
A. Only "approve" and "reject" (lowercase)  
B. "approve", "reject", "approved", "rejected"  
C. Any non-empty string  
D. Other (please describe)

**Recommended:** A - The docstring says "the decision is approve or reject" and `approvals.py` only creates tokens with these two words.

[Answer]: 

---

### 5. Signature length validation
Should `check_token()` reject tokens where the signature is not exactly 64 hexadecimal characters?

**Options:**
A. Yes, reject if not exactly 64 hex chars  
B. Accept any hex string  
C. Accept any string in the signature position  
D. Other (please describe)

**Recommended:** A - HMAC-SHA256 produces exactly 32 bytes = 64 hex characters, and the docstring specifies this.

[Answer]: 

---

### 6. Database transaction in record_decision
Since `record_decision()` doesn't commit, what should it do with the connection it receives?

**Options:**
A. Execute the UPDATE and return; let the caller handle commit/rollback  
B. Execute BEGIN before the UPDATE  
C. Execute COMMIT at the end  
D. Other (please describe)

**Recommended:** A - The docstring says "Don't commit: approvals.py runs this inside its own transaction" and the code in `approvals.py` shows it manages BEGIN/COMMIT/ROLLBACK itself.

[Answer]: 

---

## Assumptions

1. The secret key is always exactly 32 bytes (256 bits), as created by `approvals.py`.
2. Token expiry timestamps are Unix timestamps (seconds since 1970-01-01 00:00:00 UTC).
3. The signature is always lowercase hexadecimal (Python's `.hex()` produces lowercase).
4. All token parts are separated by exactly one dot, with no leading/trailing whitespace in the parts themselves.
5. The claims table's `status` column is updated by `record_decision()`; the `decided_by` column is set by the caller in `approvals.py`.
