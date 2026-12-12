#!/usr/bin/env python3
"""Manual test without pytest - quick validation"""
import sys
sys.path.insert(0, '.')

print("=" * 60)
print("Manual Validation Test")
print("=" * 60)

# Test 1: Import modules
print("\n1. Testing imports...")
try:
    import build_index
    import handbook_search
    print("   ✓ Modules imported successfully")
except Exception as e:
    print(f"   ✗ Import failed: {e}")
    sys.exit(1)

# Test 2: split_into_rules
print("\n2. Testing split_into_rules()...")
try:
    from pathlib import Path
    handbook_text = Path("handbook/finance-policy.md").read_text(encoding="utf-8")
    cleaned = build_index.clean_markdown(handbook_text)
    rules = build_index.split_into_rules(cleaned)
    
    assert len(rules) == 12, f"Expected 12 rules, got {len(rules)}"
    print(f"   ✓ Found {len(rules)} rules")
    
    # Check FIN-001
    fin001 = next((r for r in rules if r["rule_id"] == "FIN-001"), None)
    assert fin001 is not None, "FIN-001 not found"
    assert fin001["title"] == "Meals", f"Wrong title: {fin001['title']}"
    assert "2,500" in fin001["text"], "2,500 not in FIN-001 text"
    assert "FIN-003" not in fin001["text"], "FIN-003 should not be in FIN-001 text"
    print(f"   ✓ FIN-001 has correct boundaries")
    
except Exception as e:
    print(f"   ✗ split_into_rules failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 3: found_rule_ids
print("\n3. Testing found_rule_ids()...")
try:
    passages = [
        {"rule_id": "FIN-001"},
        {"rule_id": "FIN-003"}
    ]
    reply = "Per FIN-099 and FIN-001, meals are covered (FIN-001)."
    result = handbook_search.found_rule_ids(reply, passages)
    
    assert result == ["FIN-001"], f"Expected ['FIN-001'], got {result}"
    print(f"   ✓ Filtered correctly: {result}")
    
except Exception as e:
    print(f"   ✗ found_rule_ids failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("✅ All manual tests passed!")
print("=" * 60)
