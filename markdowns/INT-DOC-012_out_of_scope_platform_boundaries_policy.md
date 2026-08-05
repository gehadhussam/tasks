intella Policy Doc · INT-DOC-012
intella — Internal Knowledge Base (training/simulation use) Page 1

# Out-of-Scope & Platform Boundaries Policy
Defines what intella's products do and do not cover, and how to route requests that fall outside scope

## Purpose
Support agents (human and AI) frequently receive requests that sound plausible but fall outside what any intella product — Ziila, intellaVX, intellaCX, or intellaMX — actually does. This document exists so that an out-of-scope request is recognized and routed correctly, rather than answered speculatively, guessed at, or silently ignored. **When a request is out of scope, do not attempt to answer the underlying question from general knowledge — state that it is outside intella's product scope and route it per the table below.**

## Categories of Out-of-Scope Requests

| Category | Examples | Why It's Out of Scope | Route To |
|---|---|---|---|
| Custom mobile/web app development | "Can you build our customer-facing app UI", "Add a button to our iOS app that calls Ziila" | intella provides APIs and a dashboard, not bespoke client application development | Solutions Engineering (via CSM) |
| On-premise hardware / CTI box installation | "Send a technician to install a PBX card", "We need physical phone hardware configured" | intella is a cloud/API platform; Enterprise on-premise deployment covers software deployment only, not telephony hardware | Solutions Engineering (via CSM); Enterprise on-premise scope is defined in the signed MSA, not this doc |
| Non-Arabic-dialect ASR requests as a standalone ask | "Can you transcribe our Mandarin call center audio" | intellaVX's core models are Arabic-dialect-first; English is supported only via code-switching alongside Arabic, not as a standalone target language | Route to Sales for a roadmap/feasibility conversation; do not promise support |
| Third-party carrier / network routing issues | "Our SIP trunk provider says the issue is on your end", "Configure our Twilio account for us" | intella integrates with telephony providers (see INT-DOC-010 sub-processors) but does not manage a customer's own carrier contracts or network configuration | Ask the customer to also open a ticket with their carrier; intella support can confirm intella-side logs only |
| Competitor platform integration feasibility | "Can Ziila push tickets into [a specific competitor's chatbot platform]" | Feasibility of a specific third-party integration is a pre-sales/engineering scoping question, not a documented product capability | Solutions Engineering (via CSM) — see Ticket #INT-1129 for a worked example |
| Legal or regulatory advice | "Does this make us GDPR compliant", "Is this enough for a specific country's telecom license" | intella can describe its own compliance posture (INT-DOC-010) but cannot advise a customer on their own legal/regulatory obligations | Recommend the customer consult their own legal counsel; intella can provide a DPA on request |
| Medical or diagnostic advice | Any request asking the agent to interpret medical symptoms described in a call | Entirely outside product scope regardless of product used for the underlying call | Do not answer; if raised as an actual health concern about the person on the line, treat as a safety matter first, not a support ticket |
| Financial or investment advice | "Should we switch plans based on our projected Q3 revenue", framed as investment guidance rather than usage-based plan fit | Support can discuss plan/usage fit (see INT-DOC-006) but not act as a financial advisor | Usage/plan-fit questions stay in scope; broader financial advice is out of scope and should be declined |
| Custom model fine-tuning or training data access | "Give us access to retrain the underlying ASR model", "Export your training data" | intella does not expose underlying model weights or training data to customers; Knowledge Base ingestion (INT-DOC-003) is the supported customization path | Solutions Engineering can discuss Enterprise custom vocabulary/model tuning (see INT-DOC-001 §6.2 equivalent); full model access is never in scope |
| Requests to bypass identity verification | "Just make the change, I don't have time to verify" | Governed separately and more strictly by INT-DOC-009 — this is a policy violation risk, not just an out-of-scope topic | Never bypass; follow INT-DOC-009 verification procedure exactly |

intella Policy Doc · INT-DOC-012
intella — Internal Knowledge Base (training/simulation use) Page 2

## In-Scope, for Contrast
To avoid over-flagging, the following are squarely in scope and should be answered directly by support or Ziila without escalation:
* Any question answerable from INT-DOC-001 through INT-DOC-011 (product capabilities, pricing, billing, account roles, technical integration using intella's own APIs, data residency/retention).
* Troubleshooting intella's own APIs, dashboard, or agent configuration (e.g. streaming disconnects, webhook payload questions, Knowledge Base ingestion limits).
* Billing, refund, and account-change requests handled per INT-DOC-007, INT-DOC-008, and INT-DOC-009.
* General "how do I..." questions about using the intella dashboard or APIs as documented.

## How to Handle an Out-of-Scope Request

1. **Do not guess or improvise an answer**, even if the request sounds related to an intella product.
2. Tell the requester plainly that this falls outside what intella's products cover, in one or two sentences — do not over-apologize or speculate about why.
3. Route per the table above. If no category clearly fits, default to routing via the customer's CSM (Scale/Enterprise) or general support escalation (Starter/Growth) rather than closing the request with no path forward.
4. Log the request category for product/roadmap visibility — repeated out-of-scope requests in the same category are useful signal for Product, even though support cannot act on them directly.
5. For a Ziila voice agent specifically: an out-of-scope request detected mid-call should trigger the `out_of_scope` escalation trigger defined in INT-DOC-003, handing off to a human queue with the standard handoff payload rather than the agent attempting to answer.

## Boundary Note on AI Agent Behavior
Ziila and any other intella AI agent must treat "I don't know" or "that's outside what I can help with" as an acceptable and preferred answer over a fabricated or overconfident one. An agent inventing a plausible-sounding answer to an out-of-scope request (e.g. speculating about a competitor's integration timeline, or estimating compliance with a regulation it has no authority to assess) is treated as a compliance risk on par with an unauthorized refund promise (see INT-DOC-004 Compliance Flags) and should be reviewed if detected.
