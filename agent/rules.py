"""Deterministic policy rules. No LLM is used to decide eligibility."""
from datetime import date
from config import POLICY

def claim_window_status(claim_type: str, expiry_date: date, claim_date: date) -> dict:
    kind = (claim_type or "").strip().lower()
    days_from_expiry = (claim_date - expiry_date).days
    if kind in {"ne", "near expiry", "near_expiry"}:
        ok = -POLICY["ne_claim_days_before_expiry"]["value"] <= days_from_expiry <= 0
        return {"status": "within_window" if ok else "outside_window",
                "days_from_expiry": days_from_expiry,
                "policy": POLICY["ne_claim_days_before_expiry"]["source"]}
    if kind in {"expired", "expiry"}:
        ok = 0 <= days_from_expiry <= POLICY["expired_claim_days_after_expiry"]["value"]
        return {"status": "within_window" if ok else "outside_window",
                "days_from_expiry": days_from_expiry,
                "policy": POLICY["expired_claim_days_after_expiry"]["source"]}
    return {"status": "not_evaluated", "reason": "Claim type not covered by expiry-window rule."}

def credit_note_sla_status(received_date: date, credit_note_date: date | None, as_of: date) -> dict:
    end = credit_note_date or as_of
    elapsed = (end - received_date).days
    sla = POLICY["credit_note_sla_days"]["value"]
    return {"elapsed_days": elapsed, "sla_days": sla,
            "status": "met" if credit_note_date and elapsed <= sla else
                      ("overdue" if elapsed > sla else "pending_within_sla"),
            "policy": POLICY["credit_note_sla_days"]["source"]}

def foc_cap_status(foc_pct: float) -> dict:
    cap = POLICY["scheme_foc_cap_pct"]["value"]
    return {"status": "within_cap" if foc_pct <= cap else "above_cap",
            "foc_pct": foc_pct, "cap_pct": cap,
            "requires_cfo_approval_if_above": True,
            "policy": POLICY["scheme_foc_cap_pct"]["source"]}

def remaining_shelf_life_pct(manufacture_date: date, expiry_date: date, invoice_date: date) -> float | None:
    total = (expiry_date - manufacture_date).days
    remaining = (expiry_date - invoice_date).days
    if total <= 0: return None
    return round(100 * remaining / total, 2)

def stockist_rsl_status(rsl_pct: float | None) -> dict:
    threshold = POLICY["stockist_minimum_remaining_shelf_life_pct"]["value"]
    if rsl_pct is None:
        return {"status": "needs_human", "reason": "Cannot calculate RSL without valid manufacture, expiry and invoice dates."}
    return {"status": "meets_policy" if rsl_pct >= threshold else "below_policy",
            "rsl_pct": rsl_pct, "threshold_pct": threshold,
            "policy": POLICY["stockist_minimum_remaining_shelf_life_pct"]["source"]}
