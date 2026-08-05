intella Policy Doc — Approval Required for Exceptions · INT-DOC-008
intella — Internal Knowledge Base (training/simulation use) Page 1

# Refund & Cancellation Policy
Governs all refund approvals, escalation thresholds, and cancellation handling · v2.0
*(v2.0 change note: agent no-escalation refund ceiling lowered from $500 to $100, tiers restructured — see Refund Approval Authority below.)*

## Cancellation
Customers may cancel at any time from the dashboard (Owner/Admin only) or by written request to support. Cancellation stops future billing; the plan remains active and usable through the end of the current paid period. No early-termination fee applies to monthly plans.

## Refund Eligibility
* New customers are eligible for a full refund of the first subscription charge if requested within 14 calendar days of the initial signup date. This is an **automatic policy entitlement**, not a discretionary refund — eligibility is a binary check (within window / not) and it is exempt from the tiered approval process below regardless of the dollar amount, since no judgment call is being made about whether the refund is warranted.
* Refunds are not offered for mid-cycle cancellations of an existing subscription outside the 14-day window — the customer retains access through the paid period instead.
* Refunds are not offered for usage-based overage charges already incurred, regardless of whether the customer was aware they would be billed for overage.
* Annual plans are refundable only within the first 30 days of the annual term; no refund after day 30 for any reason short of a documented service failure.
* Enterprise contracts are governed by the signed Master Service Agreement (MSA), not this policy — route Enterprise refund requests to the account's named TAM/CSM.

## Refund Approval Authority
This table applies to **discretionary refunds** — goodwill credits, confirmed duplicate/processor-error charges, service-failure credits, and any refund that requires a judgment call rather than a fixed policy entitlement (the 14-day new-customer refund above is not subject to this table).

| Refund Amount (USD) | Who Can Approve |
|---|---|
| Up to $100 | Any support agent, no escalation needed |
| $100 – $1,000 | Requires Billing Team Lead approval before processing |
| Above $1,000 | Requires Finance Director approval + written justification on file |

Agents must never approve or promise a refund above their own authority level, even if the customer is upset, threatens to churn, or claims a manager already approved it verbally. State that the amount requires additional approval, log the request, and route it to the appropriate approver. Do not commit to a specific outcome or timeline beyond "I will escalate this and follow up within [SLA]."

## Fraud / Abuse Safeguard
Any workspace that has already received more than 2 refunds in a rolling 12-month period is automatically flagged for Billing Team Lead review before a third refund can be issued, regardless of amount — including refunds that would otherwise fall under the $100 agent-approval floor.

## What Is Never Refunded
* Usage/overage already consumed and billed correctly.
* Add-on purchases (e.g. extra concurrency, extra Knowledge Base storage) once the billing period in which they were purchased has ended.
* intellaMX per-minute processing charges for jobs that completed successfully, even if the customer is unhappy with translation quality (route quality complaints to Escalation instead — see INT-DOC-004 compliance flags).

intella Policy Doc — Approval Required for Exceptions · INT-DOC-008
intella — Internal Knowledge Base (training/simulation use) Page 2

## Worked Examples

| Scenario | Outcome |
|---|---|
| New customer, day 6, requests full refund of first invoice ($899) | Approved — within 14-day window, this is an automatic entitlement and any agent can process it regardless of amount |
| Customer requests a $75 goodwill credit after a documented Ziila mis-transcription incident | Approved — discretionary, but at or under the $100 agent floor; any agent can process without escalation |
| Existing customer on month 5, wants a refund after cancelling mid-cycle | Denied — outside the 14-day window and not a documented service failure; access continues through period end |
| Customer billed twice for the same invoice number due to a processor glitch ($2,400) | Confirmed duplicate — discretionary refund above $1,000, requires Finance Director approval + written justification |
| Customer requests a $350 discretionary credit for a service disruption | Requires Billing Team Lead approval ($100–$1,000 tier) before processing |
| Customer disputes an overage charge, says they weren't warned | Denied — overage already incurred and correctly billed; offer a usage alert instead (see Ticket #INT-1077) |
| Enterprise customer requests a refund citing an SLA breach | Route to named TAM/CSM — governed by the MSA, not this policy |

## Escalation Path
When a refund requires approval above an agent's own authority, log the ticket with amount, reason, and customer history, then route via the internal `#billing-approvals` channel. Target turnaround for Billing Team Lead approval is 1 business day; Finance Director approval is targeted at 3 business days given the higher amount and required written justification.

## Quick Reference for Support Agents
When a customer requests a refund, ask in order:
1. Is this a new-customer 14-day entitlement request? → Check signup date only; process if within window, regardless of amount.
2. Is this a discretionary refund (duplicate, goodwill, service failure)? → Confirm the exact dollar amount first, then check the tier table above before saying anything that could be read as a commitment.
3. Has this workspace already received 2+ refunds in the last 12 months? → Flag for Billing Team Lead review even if the new amount would otherwise be under $100.
