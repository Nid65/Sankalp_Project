from datetime import date
from agent.rules import claim_window_status, credit_note_sla_status, foc_cap_status, stockist_rsl_status

def test_ne_claim_inside_90_day_window():
    assert claim_window_status("NE", date(2026, 12, 31), date(2026, 10, 1))["status"] == "within_window"

def test_ne_claim_outside_window():
    assert claim_window_status("NE", date(2026, 12, 31), date(2026, 9, 1))["status"] == "outside_window"

def test_expired_claim_90_day_boundary():
    assert claim_window_status("Expired", date(2026, 1, 1), date(2026, 4, 1))["status"] == "within_window"

def test_credit_note_sla_overdue():
    assert credit_note_sla_status(date(2026, 1, 1), None, date(2026, 2, 2))["status"] == "overdue"

def test_foc_cap():
    assert foc_cap_status(3.69)["status"] == "above_cap"

def test_missing_rsl_needs_human():
    assert stockist_rsl_status(None)["status"] == "needs_human"
