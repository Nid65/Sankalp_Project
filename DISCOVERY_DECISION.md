# Discovery decision and evidence

## Problem
The channel team is simultaneously experiencing expiry/NE returns and stockist shortages. Supply Chain and Commercial Finance work from fragmented extracts and manual checks, so weekly prioritisation is slow and hard to audit.

## Evidence (training pack)
- QBR Q1 FY27: primary ₹51.36 Cr; NE/expiry claims ₹1.415 Cr (2.75%); fill rate 90.9%; claim-to-CN TAT 46 days vs 30-day policy; QS FOC 3.69% vs 3% cap; CFA stock ₹14.05 Cr at PTS. Source: `06_qbr_finance_and_mis_pack.pdf`, pp.1–2.
- Extract audit: claims 4,526 rows; 884 invoice refs missing; 23 exact duplicated claim rows. Exact duplicate rows are not proof of duplicate payout.
- CSV/QBR reconciliation: claim CSV Q1 populated values ₹1.3692 Cr vs QBR ₹1.415 Cr; fill-rate calculation 87.95% vs QBR 90.9%. Both require Finance definition bridge; do not show as equivalent.
- QBR and interviews/inbox indicate North shortages and East lower demand/overstock, but no secondary sales are provided.
- Voice-note summary in `DISCOVERY_AND_EVIDENCE.md` (separate audit artifact) is qualitative and stakeholder-reported; do not treat speech as ERP proof. Validate each audio quotation against original recording before external presentation.

## MVP
Weekly, read-only exception queue:
1. CFA batch stock ranked by days to expiry and <60-day policy block threshold.
2. Claim lookup and deterministic claim-window / credit-note SLA / FOC checks, with missing evidence routed to human review.
3. Evidence source file + row attached to every record.

## Exclusions
No true demand forecasting, no FEFO failure diagnosis, no auto claim decision, no write-back, no automated transfers, no savings claim.
