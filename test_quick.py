from claim_rules import decide_claim
from datetime import date

# Test case: claim that should be approved
result = decide_claim(
    {'employee_id': 'E012', 'grade': '3', 'vendor': 'Cafe Aroma', 'expense_date': '2026-12-07', 'amount': 1200},
    {'meal_limit': {'1': 1500.0, '2': 2000.0, '3': 2500.0}, 'max_age_days': 30},
    [],
    date(2026, 12, 9)
)

print(f"Decision: {result['decision']}")
print(f"Decided by: {result['decided_by']}")
print(f"All checks passed: {all(c['passed'] for c in result['checks'])}")
print(f"Number of checks: {len(result['checks'])}")
