# Module 5: Execution Plan

## Files to Change

### `links.py` (modify)
Implement the four functions that are currently stubs:

1. **`sign(payload: str, key: bytes) -> str`**
   - Use Python's `hmac` module with `hashlib.sha256`
   - Convert the HMAC digest to 64 lowercase hex characters
   - Return the signature string

2. **`make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`**
   - Build the payload by joining claim_id, decision, and expires_at with dots
   - Call `sign()` to get the signature
   - Join all four parts with dots and return

3. **`check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`**
   - Split the token on dots; verify exactly 4 parts
   - Validate claim_id matches pattern `EXP-` followed by digits
   - Validate decision is "approve" or "reject"
   - Validate expiry is numeric (digits only)
   - Validate signature is exactly 64 hexadecimal characters
   - Recompute the signature from the first three parts
   - Compare using `hmac.compare_digest()` (never `==`)
   - If signature invalid or any validation fails: return `("invalid", "", "")`
   - If `now >= expires_at`: return `("expired", claim_id, decision)`
   - Otherwise: return `("ok", claim_id, decision)`

4. **`record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`**
   - Execute one UPDATE statement with WHERE clause: `claim_id = ? AND status = 'manager_review'`
   - Set `status = new_status` and `decided_by = 'manager'`
   - Check the cursor's `rowcount` attribute: 1 means first click, 0 means already decided
   - Return True if rowcount is 1, False otherwise
   - Do not call `commit()` or `rollback()`

## Tests to Run

1. **`uv run pytest tests/test_module5.py`** - Run the module 5 unit tests
2. **`uv run pytest`** - Verify all earlier modules still pass
3. **`uv run approvals.py list`** - Show waiting claims with links (requires at least one claim in manager_review status)
4. **`uv run approvals.py decide "<approve_link>"`** - Record the first decision
5. **`uv run approvals.py decide "<approve_link>"`** - Verify second click changes nothing
6. **`uv run check.py`** - Run all project checks

## What We Will Not Do

- Not changing any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Not adding new functions beyond the four required ones
- Not adding logging or print statements to the functions
- Not storing or caching signatures anywhere
- Not creating database tables or modifying schema
- Not adding a web interface or CLI beyond what's already given

## Order of Implementation

1. Implement `sign()` first (simplest, needed by others)
2. Implement `make_token()` second (uses `sign()`)
3. Implement `check_token()` third (most complex validation logic)
4. Implement `record_decision()` last (database operation)
5. Run tests after all four are complete
6. Test the full flow with `approvals.py` commands
