# Module 5: Requirements

## Goal

Implement four functions in `links.py` that enable secure, tamper-proof approval links for manager decisions with "first click wins" semantics. Each link carries an HMAC-SHA256 signature that prevents forgery, and database-level concurrency control ensures only the first decision is recorded even under simultaneous clicks.

## Functional Requirements

### FR1: HMAC-SHA256 Signature Generation
`sign(payload, key)` creates a cryptographic signature of the payload string using HMAC-SHA256 with the provided key. The signature is returned as exactly 64 lowercase hexadecimal characters.

**Why:** HMAC provides both authentication (proves the desk created the link) and integrity (detects any tampering). SHA256 is the industry-standard hash function for security.

**Test:** `test_the_signature_is_hmac_sha256_in_hex` verifies the signature format, uniqueness per input, and key dependency.

---

### FR2: Token Construction
`make_token(claim_id, decision, expires_at, key)` builds a token string in the exact format: `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 of the first three parts joined by dots.

**Why:** This structure embeds all necessary information (what claim, what decision, when it expires) in the link itself, eliminating the need for server-side session storage. The signature covers all parts so none can be altered.

**Test:** `test_a_good_link_works` confirms correct token structure with 4 parts separated by dots.

---

### FR3: Token Validation
`check_token(token, key, now)` validates a token's structure, signature, and expiry. It returns a tuple `(outcome, claim_id, decision)` where outcome is:
- `"invalid"` if the token has wrong form (not 4 parts, claim_id not matching EXP-####, decision not "approve" or "reject", expiry not numeric, signature not exactly 64 hex chars) or if the signature doesn't match
- `"expired"` if `now >= expires_at` (at or after the expiry time)
- `"ok"` if all checks pass

For "invalid", claim_id and decision are empty strings. Signatures are compared using `hmac.compare_digest()` to prevent timing attacks.

**Why:** Validating the token structure first prevents crashes from malformed input. Verifying the signature proves authenticity. Checking expiry enforces the time limit. Using constant-time comparison prevents attackers from learning signature bytes through timing measurements.

**Tests:**
- `test_a_changed_letter_is_refused`: any alteration breaks the signature
- `test_a_link_signed_with_another_key_is_refused`: wrong key fails validation
- `test_a_badly_formed_token_is_refused`: malformed tokens return "invalid"
- `test_an_expired_link_is_refused`: tokens at or past expiry return "expired"

---

### FR4: Atomic Decision Recording
`record_decision(conn, claim_id, new_status)` updates the claim's status and decided_by field only if the claim is currently in `manager_review` status. It uses a single guarded UPDATE statement with a WHERE clause that includes `status = 'manager_review'`. The function returns `True` if a row was updated (this click was first) or `False` if no row was updated (someone already decided). The function does not commit; the caller manages the transaction.

**Why:** The WHERE clause with the status check is atomic at the database level. Two simultaneous clicks both execute the UPDATE, but only one will find `status = 'manager_review'` still true; the other finds nothing to update. This "compare-and-swap" pattern is the standard solution for race conditions. Not committing allows the caller to coordinate this update with other operations (like recording the decision timestamp) in a single transaction.

**Tests:**
- `test_the_first_click_records_the_decision`: first click updates the status and returns True
- `test_a_second_click_changes_nothing`: second click finds status already changed, updates nothing, returns False
- `test_a_claim_that_is_not_waiting_is_never_changed`: claims not in manager_review are never updated

---

## Guardrails

### G1: No Timing Attacks
Signature comparison uses `hmac.compare_digest()`, never `==`. This ensures comparison takes constant time regardless of how many bytes match, preventing attackers from probing for the correct signature byte by byte.

**Enforcement:** Code review before approval; `check_token()` implementation is verified to use `hmac.compare_digest()`.

---

### G2: No Race Conditions
Decision recording uses one guarded UPDATE with no separate read. Two clicks at the same microsecond are handled correctly: only the first finds `status = 'manager_review'` and updates it.

**Enforcement:** Code review; `record_decision()` implementation is verified to use `WHERE status = 'manager_review'` and no prior SELECT.

---

### G3: Transaction Isolation
`record_decision()` does not commit or manage transactions. The caller (`approvals.py`) controls BEGIN, COMMIT, and ROLLBACK.

**Enforcement:** Code review; `record_decision()` contains no `conn.commit()` or `conn.rollback()` call.

---

### G4: Key Security
The secret key is never logged, printed, or committed to version control. The file `data/approval.key` is already in `.gitignore`.

**Enforcement:** Pre-commit check verifies the key file is not staged. Code review ensures no print/log statements output the key value.

---

## How Each Requirement Will Be Tested

1. **FR1-FR3**: `uv run pytest tests/test_module5.py` runs unit tests that call the functions directly with known inputs and verify outputs.

2. **FR4**: Module 5 tests use an in-memory SQLite database to verify the guarded UPDATE logic without side effects.

3. **Integration**: `uv run approvals.py list` and `uv run approvals.py decide "<link>"` exercise the full flow with the real database and demonstrate that decisions are recorded once.

4. **All modules**: `uv run pytest` and `uv run check.py` confirm that the new code doesn't break existing functionality.

5. **Key security**: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` before commit finds nothing (key file excluded).
