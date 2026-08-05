intella Policy Doc · INT-DOC-007
intella — Internal Knowledge Base (training/simulation use) Page 1

# Billing & Invoicing Policy
Invoice cycle, payment methods, proration, and disputed-charge handling · v1.2

## Invoice Cycle
Subscription invoices are generated on the 1st of each month and are due net 15. Usage overage from the prior cycle (minutes beyond the plan's pooled allowance, plus any intellaMX per-minute usage) is billed in arrears on the same invoice as the following month's subscription charge — this is why customers often see two distinct line items or, in rare cases, two separate charges close together in their bank statement.

## Payment Methods
* Credit/debit card (Visa, Mastercard, Amex) — required for Starter and Growth.
* Bank transfer / wire — available for Scale and Enterprise on request.
* Card on file is charged automatically on the invoice due date unless bank transfer has been explicitly arranged.

## Late Payment

| Days Past Due | Action |
|---|---|
| 1-5 | Grace period; automatic retry of payment method; email reminder sent |
| 6-14 | Account flagged "payment overdue" in dashboard; second and third reminder emails |
| 15-29 | Service throttled to Starter-tier limits (rate limits, concurrency) until paid |
| 30+ | Service suspended; data retained per INT-DOC-010 for 30 additional days before deletion |

## Proration Rules
Mid-cycle upgrades are prorated based on days remaining in the current cycle and billed on the next invoice. Mid-cycle downgrades and cancellations are not prorated or refunded for the current cycle — the plan remains active (at current tier) through the end of the paid period.

intella Policy Doc · INT-DOC-007
intella — Internal Knowledge Base (training/simulation use) Page 2

## Disputed / Duplicate Charge Process
If a customer believes they were charged incorrectly or twice for the same thing:
* Collect the invoice number(s) or transaction ID(s) for both charges being compared.
* Check the Billing tab in the dashboard: distinguish between a subscription renewal charge, an overage charge from the prior cycle, and a one-off charge (e.g. add-on purchase). Two similarly-sized charges on the same day are very often a renewal + a prior-cycle overage invoice, not a duplicate.
* If genuinely duplicated (identical invoice number charged twice, or a processor-side double-charge), the support agent may refund the confirmed duplicate directly if it is **$100 or less**, per the agent-level approval tier in INT-DOC-008. Confirmed duplicates above $100 must be routed through the same tiered approval process as any other refund (Billing Team Lead for $100–$1,000, Finance Director above $1,000) — being a confirmed duplicate does not itself grant a higher approval tier, it simply means the refund is not disputed on eligibility grounds.
* If not a duplicate, explain the breakdown to the customer using the invoice line items; do not issue a refund for correctly billed usage.
* All disputes are logged and typically resolved within 5-10 business days even when no refund is due, so the customer has a written explanation on file.

## How to Read an intella Invoice

| Line Item Prefix | Meaning |
|---|---|
| SUB- | Subscription base fee for the plan tier, current cycle |
| OVG- | Overage charge for pooled minutes used beyond the plan allowance in the prior cycle |
| MX- | intellaMX per-minute usage (subtitling/dubbing), current cycle |
| ADD- | Add-on purchase (extra concurrency, storage, CX add-on, Premium SLA) |
| CR- | Credit applied (goodwill credit, confirmed duplicate refund, proration credit) |

## Common Ambiguous Cases
* **Two charges, same day, same amount:** almost always a subscription renewal (SUB-) landing on the same day as a prior-cycle overage invoice (OVG-) — check invoice numbers before assuming a duplicate. See Ticket #INT-1077 for a full worked example. Note: in that example the two charges were *different* amounts ($899 renewal vs $1,792 overage) that happened to post the same day, not identical amounts — a true duplicate will show the identical amount **and** the identical invoice number.
* **Charge after cancellation:** expected if cancellation was submitted after that cycle's invoice had already generated; the plan remains billable through the end of the paid period per policy.
* **Currency mismatch on statement:** can occur when the customer's bank applies its own FX conversion on top of an AED/SAR invoice; this is a bank-side conversion, not an intella pricing error, and support should not attempt to explain a specific bank's FX margin.
