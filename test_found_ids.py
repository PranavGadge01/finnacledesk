#!/usr/bin/env python3
"""Test found_rule_ids - no dependencies needed"""
import re

# Copy from handbook_search.py
RULE_ID = re.compile(r"\b[A-Z]+-\d{3}\b")

def found_rule_ids(reply: str, passages: list[dict]) -> list[str]:
    passage_ids = {passage["rule_id"] for passage in passages}
    mentioned_ids = RULE_ID.findall(reply)
    filtered_ids = [
        rule_id for rule_id in dict.fromkeys(mentioned_ids)
        if rule_id in passage_ids
    ]
    return filtered_ids

# Test it
print("Testing found_rule_ids...")

passages = [
    {"rule_id": "FIN-001"},
    {"rule_id": "FIN-003"}
]

# Test 1: Filter out made-up ID
reply1 = "Per FIN-099 and FIN-001, meals are covered (FIN-001)."
result1 = found_rule_ids(reply1, passages)
print(f"Test 1: {result1}")
assert result1 == ["FIN-001"], f"Expected ['FIN-001'], got {result1}"
print("✓ Filters out FIN-099 (not in passages)")
print("✓ Keeps FIN-001 only once (deduplicated)")

# Test 2: Keep only found IDs in order
reply2 = "See FIN-003 and FIN-001 for details."
result2 = found_rule_ids(reply2, passages)
print(f"\nTest 2: {result2}")
assert result2 == ["FIN-003", "FIN-001"]
print("✓ Returns IDs in order they appear in reply")

print("\n✅ found_rule_ids works correctly!")
