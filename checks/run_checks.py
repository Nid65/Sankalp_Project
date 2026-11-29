"""Small executable smoke check for policy boundary rules."""
from datetime import date
from agent.rules import claim_window_status, credit_note_sla_status, foc_cap_status, stockist_rsl_status

checks = [
    ("NE at 90 days", claim_window_status("NE", date(2026, 12, 31), date(2026, 10, 2))["status"], "within_window"),
    ("NE at 91 days", claim_window_status("NE", date(2026, 12, 31), date(2026, 10, 1))["status"], "outside_window"),
    ("Expired at 90 days", claim_window_status("Expired", date(2026, 1, 1), date(2026, 4, 1))["status"], "within_window"),
    ("CN after 31 days", credit_note_sla_status(date(2026, 1, 1), None, date(2026, 2, 1))["status"], "overdue"),
    ("FOC above cap", foc_cap_status(3.69)["status"], "above_cap"),
    ("Missing RSL", stockist_rsl_status(None)["status"], "needs_human"),
]
failed = 0
for name, actual, expected in checks:
    ok = actual == expected
    print(f"{'PASS' if ok else 'FAIL'} | {name} | actual={actual} expected={expected}")
    failed += not ok
raise SystemExit(1 if failed else 0)
