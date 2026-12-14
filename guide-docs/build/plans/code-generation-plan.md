# Module 5: Code Generation Plan

## Step 1: Import required modules at the top of links.py
- [x] Add `import hmac`
- [x] Add `import hashlib`
- [x] Add `import re` (for claim ID pattern validation)

## Step 2: Implement sign() function
- [x] Create HMAC object using `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Get the digest and convert to hex: `.hexdigest()`
- [x] Return the hex string (automatically lowercase)

## Step 3: Implement make_token() function
- [x] Build payload string: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get signature
- [x] Return `f"{payload}.{signature}"`

## Step 4: Implement check_token() function - structure validation
- [x] Split token on "." into parts
- [x] Check length is exactly 4, if not return `("invalid", "", "")`
- [x] Extract claim_id, decision, expiry_str, signature from parts

## Step 5: Implement check_token() function - claim_id validation
- [x] Use regex pattern `^EXP-\d+$` to validate claim_id format
- [x] If pattern doesn't match, return `("invalid", "", "")`

## Step 6: Implement check_token() function - decision validation
- [x] Check decision is exactly "approve" or "reject"
- [x] If not, return `("invalid", "", "")`

## Step 7: Implement check_token() function - expiry validation
- [x] Check expiry_str contains only digits using `.isdigit()`
- [x] If not, return `("invalid", "", "")`
- [x] Convert to int: `expires_at = int(expiry_str)`

## Step 8: Implement check_token() function - signature validation
- [x] Check signature is exactly 64 characters
- [x] Check all characters are hexadecimal using regex or character check
- [x] If not valid hex, return `("invalid", "", "")`

## Step 9: Implement check_token() function - signature verification
- [x] Rebuild payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Compute expected signature: `expected = sign(payload, key)`
- [x] Compare using `hmac.compare_digest(signature, expected)` (NEVER use `==`)
- [x] If signatures don't match, return `("invalid", "", "")`

## Step 10: Implement check_token() function - expiry check
- [x] Check if `now >= expires_at`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

## Step 11: Implement record_decision() function
- [x] Write SQL: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?`
- [x] Parameters: `(new_status, "manager", claim_id, "manager_review")`
- [x] Execute the UPDATE and capture cursor
- [x] Check `cursor.rowcount`
- [x] Return `True` if rowcount == 1, else `False`
- [x] Do NOT call commit() or rollback()

## Step 12: Run module 5 tests
- [x] Execute `uv run pytest tests/test_module5.py -v`
- [x] Verify all tests pass
- [x] If failures, debug and fix before proceeding

## Step 13: Run all tests
- [ ] Execute `uv run pytest -v`
- [ ] Verify all earlier module tests still pass
- [ ] If failures, investigate and fix

## Step 14: Run check.py
- [ ] Execute `uv run check.py`
- [ ] Verify all checks pass

## Step 15: Test with approvals.py commands
- [ ] Run `uv run approvals.py list` to see waiting claims
- [ ] If no claims waiting, file RC-10 as E013
- [ ] Copy an Approve link from the output
- [ ] Run `uv run approvals.py decide "<link>"` to record decision
- [ ] Run the same command again to verify "already recorded"
