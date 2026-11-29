"""Single source of truth for policy thresholds and their source references.
All values are from the fictional training pack, not real Pfizer policy.
"""
POLICY = {
    "ne_claim_days_before_expiry": {
        "value": 90, "unit": "days",
        "source": "02_trade_terms_and_returns_policy.pdf, CO-POL-014 v4.2, §5.2, p.3"
    },
    "expired_claim_days_after_expiry": {
        "value": 90, "unit": "days",
        "source": "02_trade_terms_and_returns_policy.pdf, CO-POL-014 v4.2, §5.2, p.3"
    },
    "bed_short_supply_claim_days_after_invoice": {
        "value": 7, "unit": "days",
        "source": "02_trade_terms_and_returns_policy.pdf, CO-POL-014 v4.2, §5.2, p.3"
    },
    "physical_verification_sla_days": {
        "value": 10, "unit": "working days",
        "source": "02_trade_terms_and_returns_policy.pdf, CO-POL-014 v4.2, §5.6, p.4"
    },
    "credit_note_sla_days": {
        "value": 30, "unit": "days",
        "source": "02_trade_terms_and_returns_policy.pdf, CO-POL-014 v4.2, §5.6, p.4"
    },
    "stockist_minimum_remaining_shelf_life_pct": {
        "value": 60, "unit": "percent",
        "source": "02_trade_terms_and_returns_policy.pdf, CO-POL-014 v4.2, §7.1, p.4"
    },
    "cfa_expiry_block_days": {
        "value": 60, "unit": "days",
        "source": "02_trade_terms_and_returns_policy.pdf, CO-POL-014 v4.2, §7.2, p.4"
    },
    "scheme_foc_cap_pct": {
        "value": 3.0, "unit": "percent of primary sales at PTS",
        "source": "02_trade_terms_and_returns_policy.pdf, CO-POL-014 v4.2, §4.4, p.2"
    },
    "scheme_stock_norm_months": {
        "value": 2.5, "unit": "months",
        "source": "02_trade_terms_and_returns_policy.pdf, CO-POL-014 v4.2, §4.5, p.3"
    },
    "cfa_replenishment_target_months": {
        "value": 2.0, "unit": "months",
        "source": "03_cnf_agreement_and_sop.pdf, SC-AGR-CF-003, Schedule 2 §2.2, p.3"
    },
    "cfa_max_shipment_months_allocation": {
        "value": 1.2, "unit": "months",
        "source": "03_cnf_agreement_and_sop.pdf, SC-AGR-CF-003, Schedule 2 §2.2, p.3"
    },
    "cfa_transfer_return_to_cdc_days": {
        "value": "10–14", "unit": "days",
        "source": "03_cnf_agreement_and_sop.pdf, SC-AGR-CF-003, Schedule 2 §2.5, p.3"
    },
}
# No invented operational expiry-risk threshold is used. Risk is ranked by days-to-expiry.
