#!/usr/bin/env python3
"""Test only split_into_rules - no chromadb needed"""
import re
from pathlib import Path

# Copy the pattern from build_index.py
RULE_ID_PATTERN = re.compile(r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*', re.MULTILINE)

# Copy the split_into_rules function
def split_into_rules(text: str) -> list[dict]:
    matches = list(RULE_ID_PATTERN.finditer(text))
    if not matches:
        return []
    rules = []
    for i, match in enumerate(matches):
        rule_id = match.group(1)
        title = match.group(2)
        text_start = match.end()
        if i + 1 < len(matches):
            text_end = matches[i + 1].start()
        else:
            text_end = len(text)
        rule_text = text[text_start:text_end].strip()
        full_content = f"{rule_id} {title}\n\n{rule_text}"
        rules.append({
            "rule_id": rule_id,
            "title": title,
            "text": rule_text,
            "full_content": full_content
        })
    return rules

# Test it
print("Testing split_into_rules...")
handbook = Path("handbook/finance-policy.md").read_text(encoding="utf-8")
# Clean markdown
handbook = re.sub(r'### \*\*([A-Z]+-\d{3})\*\* (.+?)$', r'### \1 \2', handbook, flags=re.MULTILINE)
handbook = handbook.replace(r'\.', '.')
handbook = re.sub(r'^> ([-*])', r'\1', handbook, flags=re.MULTILINE)

rules = split_into_rules(handbook)
print(f"✓ Found {len(rules)} rules")
assert len(rules) == 12

fin001 = next(r for r in rules if r["rule_id"] == "FIN-001")
print(f"✓ FIN-001 title: {fin001['title']}")
assert fin001["title"] == "Meals"
assert "2,500" in fin001["text"]
assert "FIN-003" not in fin001["text"]
print(f"✓ FIN-001 boundaries correct")

print("\n✅ split_into_rules works correctly!")
