intella Technical Doc · INT-DOC-003
intella — Internal Knowledge Base (training/simulation use) Page 1

# Ziila — Voi/Users/youssefabdelrazik/Downloads/interns_task_after_some_iteratoins_keda/INT-DOC-003_ziila_setup_configuration_guide.mdce Agent Setup & Configuration Guide
Dashboard walkthrough for configuring inbound, outbound, and co-pilot agents · v2.1

## What Ziila Is
Ziila is intella's enterprise voice agent, built on intellaVX (speech-to-text) plus proprietary industry-specific SLMs for dialogue and text-to-speech. It handles inbound service calls as an "intelligent IVR", places proactive outbound sales/collections calls, and acts as a live co-pilot for human agents (real-time transcription + suggested responses).

## Creating an Agent
* Dashboard → Agents → New Agent.
* Set the persona/preamble (system instructions), greeting line, and default dialect (or auto-detect across supported dialects).
* Attach a knowledge base (see below) so the agent can answer product/policy questions grounded in your documents rather than improvising.
* Connect a phone number (purchase in-app or port an existing DID) and assign it to the agent.
* Configure escalation triggers before going live (see below) — every production agent must have at least one escalation path to a human queue.

## Knowledge Base Ingestion
Knowledge items can be TEXT (50–5,000 characters), FILE (PDF, DOCX, TXT, HTML), or URL (auto-crawled, up to 100 URLs per item). Storage quota is shared across all agents on the workspace and scales with plan:

| Plan | Knowledge Base Storage | URLs per item |
|---|---|---|
| Starter | 5 MB | 100 |
| Growth | 25 MB | 100 |
| Scale | 100 MB | 100 |
| Enterprise | 500 MB (expandable) | 100 |

## Escalation Triggers
An active call is automatically routed to a human agent queue when any of the following occur:
* Caller says an escalation keyword ("agent", "human", "موظف", "مدير").
* Real-time sentiment score drops below -0.4 (on a -1 to 1 scale, powered by intellaCX).
* Two consecutive failed intent-recognition attempts on the same turn.
* The request falls under a category the agent's knowledge base is not configured to answer (e.g. legal advice, medical diagnosis, anything requiring identity verification beyond the configured flow).
* The request falls outside intella's supported product scope entirely — see INT-DOC-012 (Out-of-Scope & Platform Boundaries Policy). Out-of-scope requests should route to a human queue or the appropriate internal team rather than being answered by the agent.

Per-workspace escalation thresholds can be tightened temporarily (e.g. lowering the failed-intent count from 2 to 1) as a mitigation while a knowledge base or dialect gap is being fixed — see Ticket #INT-1129 for a worked example.

intella Technical Doc · INT-DOC-003
intella — Internal Knowledge Base (training/simulation use) Page 2

## Escalation Handoff Payload Schema
When Ziila escalates a call, it sends a structured JSON payload to the SIP Trunk / CCaaS CTI middleware (and, where connected, into the customer's CRM per the integrations below). This schema is the canonical handoff format — human agent co-pilot tooling and intellaCX both expect this exact shape.

```json
{
  "event": "human_escalation_initiated",
  "call_id": "string — unique call identifier",
  "timestamp": "string — ISO 8601 UTC",
  "trigger": "keyword | low_sentiment | low_confidence | out_of_scope | authority_boundary | verification_failure",
  "customer_identity": {
    "phone_number": "string, E.164 format",
    "verified_customer_id": "string or null if unverified",
    "verification_status": "authenticated_via_otp | authenticated_via_pin | unverified"
  },
  "escalation_reason": "string — one-line human-readable reason",
  "conversation_summary": "string — 2-4 sentence AI-generated summary of the interaction so far",
  "sentiment_score_at_handoff": "float, -1.0 to 1.0",
  "churn_risk_index_at_handoff": "integer, 0-100, or null if not yet computed",
  "assigned_queue": "string — target human queue name",
  "suggested_actions": ["array of strings — optional next-step suggestions for the receiving human agent"]
}
```

### Field Notes
* `trigger` must be one of the enumerated values; it maps directly to the Escalation Triggers list above plus the authority/verification triggers defined in INT-DOC-009.
* `conversation_summary` is model-generated and must not include unverified claims presented as fact (e.g. do not summarize a caller's unverified identity assertion as if it were confirmed).
* `verification_status` must reflect the actual outcome of the INT-DOC-009 verification procedure — `authenticated_via_otp`/`authenticated_via_pin` may only be set if that specific check passed.
* `suggested_actions` is advisory only; the receiving human agent is not required to follow it and it must never include a promised outcome (e.g. it may say `"review refund eligibility"` but must never say `"approve $250 refund"`).

### Example: Populated Handoff (matches Ticket #INT-1129)
```json
{
  "event": "human_escalation_initiated",
  "call_id": "call_20260614_44210",
  "timestamp": "2026-06-14T16:41:00Z",
  "trigger": "low_sentiment",
  "customer_identity": {
    "phone_number": "+9715XXXXXXXX",
    "verified_customer_id": "CUST_55190",
    "verification_status": "authenticated_via_pin"
  },
  "escalation_reason": "Repeated dialect mis-parse on claims-intake terminology, sentiment below threshold",
  "conversation_summary": "Caller (Owner, Masarat Insurance) reported two policyholder calls mishandled due to Gulf-dialect claims terminology. Requested review and reassurance on renewal risk.",
  "sentiment_score_at_handoff": -0.6,
  "churn_risk_index_at_handoff": 82,
  "assigned_queue": "enterprise_escalation_support",
  "suggested_actions": [
    "Pull both flagged call recordings before responding",
    "Check current fallback threshold configuration for this workspace",
    "Do not commit to a model-improvement timeline without checking with the model team"
  ]
}
```

## Outbound Campaigns
Outbound (proactive sales, collections, surveys) requires a consent/DNC (Do-Not-Call) list to be uploaded and enforced automatically; intella blocks outbound dialing to any number on a workspace's suppression list. Regional telecom regulations (e.g. UAE TDRA, KSA CITC) apply and are the customer's responsibility to configure correctly.

## CRM & Integrations
* Native integrations: Salesforce, HubSpot, Zoho CRM.
* Generic webhook support for any other CRM or internal system.
* Call summaries, transcripts, outcome tags, and escalation handoff payloads (see schema above) are pushed to the connected CRM automatically at call end or at the moment of escalation.

## Known Limitations
* Maximum 25 concurrent calls per agent on Growth/Scale; higher concurrency requires an Enterprise capacity add-on.
* Persona/preamble changes take up to 5 minutes to propagate to live call handling.
* Ziila cannot process payments directly; it can transfer to Billing or generate a secure payment link but does not take card details over voice.
* Ziila does not perform custom mobile app integration, on-premise hardware/CTI box installation, or third-party carrier network routing — see INT-DOC-012 for the full list of out-of-scope requests and how to route them.
