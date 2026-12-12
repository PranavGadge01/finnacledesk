"""Quick test of the three functions"""
import re
from pathlib import Path

# Test split_into_rules
import build_index

handbook_text = Path("handbook/finance-policy.md").read_text(encoding="utf-8")
cleaned = build_index.clean_markdown(handbook_text)
rules = build_index.split_into_rules(cleaned)

print(f"✓ Found {len(rules)} rules")
assert len(rules) == 12, f"Expected 12 rules, got {len(rules)}"

# Check FIN-001
fin001 = next(r for r in rules if r["rule_id"] == "FIN-001")
assert fin001["title"] == "Meals"
assert "2,500" in fin001["text"]
assert "FIN-003" not in fin001["text"]
print(f"✓ FIN-001 has correct boundaries")

# Test search and found_rule_ids with mock data
import handbook_search

# Mock passages
passages = [
    {"rule_id": "FIN-001", "title": "Meals", "text": "...", "source": "Test", "score": 0.9},
    {"rule_id": "FIN-003", "title": "Deadline", "text": "...", "source": "Test", "score": 0.8}
]

# Test found_rule_ids
reply = "Per FIN-099 and FIN-001, meals are covered (FIN-001)."
result = handbook_search.found_rule_ids(reply, passages)
assert result == ["FIN-001"], f"Expected ['FIN-001'], got {result}"
print(f"✓ found_rule_ids filters correctly")

print("\n✅ All quick tests passed!")
