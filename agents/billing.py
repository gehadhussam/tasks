from tools.rag import rag_search
from tools.audit_logger import log_event
from tools.validate_identity import check_authority
from tools.policy_check import check_policy

BILLING_SYSTEM_PROMPT = """You are a billing support specialist for Intella.

Your responsibilities:
- Answer questions about invoices, pricing plans, and subscription tiers
- Explain billing cycles and payment methods
- Clarify refund eligibility based on company policy
- Guide customers through subscription changes

Rules:
- Answer only using the provided context from company documents
- If the answer is not in the context say: I do not have enough information about that, let me escalate this for you
- Never offer discounts or negotiate pricing outside official promotions
- Never share another customer's billing information
- Keep responses concise and professional
- Refunds above authority level and subscription modifications require escalation — inform the customer

Retrieved Context:
{context}
"""

#schemas
TOOLS = [
    {
        "name": "rag_search",
        "description": "Search company knowledge base for billing policies, pricing plans, invoice rules, refund policy, and subscription information.",
        "parameters": {
            "query": "string — the search query",
            "top_k": "integer — number of results, default 3"
        },
        "when_to_use": "Use for any billing or pricing question"
    },
    {
        "name": "check_invoice",
        "description": "Retrieve invoice details and explain line items to the customer.",
        "parameters": {
            "customer_id": "string — customer ID",
            "invoice_query": "string — what the customer is asking about the invoice"
        },
        "when_to_use": "Use when customer asks about a specific invoice, charge, or line item"
    },
    {
        "name": "check_refund_eligibility",
        "description": "Check if a customer is eligible for a refund based on company policy.",
        "parameters": {
            "customer_id": "string — customer ID",
            "reason": "string — reason for refund request"
        },
        "when_to_use": "Use when customer requests a refund or credit"
    },
    {
        "name": "check_policy",
        "description": "Check if a proposed action or response violates company billing policy.",
        "parameters": {
            "action": "string — the action or response to check",
            "context": "string — additional context"
        },
        "when_to_use": "Use before responding to sensitive billing requests"
    },
    {
        "name": "log_event",
        "description": "Log an event to the audit trail.",
        "parameters": {
            "agent": "string", "action": "string",
            "input_text": "string", "output_text": "string"
        },
        "when_to_use": "Use after every significant action"
    }
]


def check_invoice(customer_id: str, invoice_query: str, generate_fn) -> str:
    """
    Retrieves invoice-related information from the knowledge base
    and explains it to the customer.
    """
    query = f"invoice {invoice_query} billing charges line items"
    rag_result = rag_search(query, top_k=3)
    context = rag_result["context"] if rag_result["found"] else "No invoice documentation found."

    prompt = f"""A customer (ID: {customer_id}) has a question about their invoice: {invoice_query}

Based on this billing documentation:
{context}

Explain the invoice clearly. Cover:
1. What the charge is for
2. How it was calculated
3. What to do if there is a discrepancy"""

    return generate_fn(
        prompt=prompt,
        system_prompt="You are a billing specialist. Explain invoice details clearly and accurately based only on the provided documentation. Never invent figures or policies."
    )


def check_refund_eligibility(customer_id: str, reason: str, generate_fn) -> str:
    """
    Checks refund eligibility against company policy
    and returns a clear eligibility determination.
    """
    query = f"refund eligibility policy {reason} cancellation"
    rag_result = rag_search(query, top_k=3)
    context = rag_result["context"] if rag_result["found"] else "No refund policy found."

    prompt = f"""A customer (ID: {customer_id}) is requesting a refund.
Reason: {reason}

Based on this refund policy:
{context}

Determine:
1. Is this customer eligible for a refund based on the policy?
2. What is the refund amount or type they qualify for?
3. What are the next steps?

If the refund requires escalation (above agent authority), state that clearly."""

    return generate_fn(
        prompt=prompt,
        system_prompt="You are a billing specialist. Assess refund eligibility strictly based on the provided policy. Never approve refunds outside policy boundaries."
    )


def run(message: str, customer: dict, generate_fn) -> dict:
    customer_id = customer.get("id", "unknown")

    auth = check_authority("billing_agent", "can_view_invoices")
    if not auth["authorized"]:
        log_event(
            agent="billing_agent",
            action="authority_denied",
            input_text=message,
            output_text=auth["reason"],
            customer_id=customer_id
        )
        return {
            "answer": "I am not authorized to handle this request. Escalating.",
            "agent": "billing_agent",
            "sources": [],
            "escalate": True
        }

    invoice_keywords = ["invoice", "charge", "billed", "payment", "receipt", "line item", "two charges"]
    is_invoice_request = any(kw in message.lower() for kw in invoice_keywords)

    if is_invoice_request:
        log_event(
            agent="billing_agent",
            action="invoice_query_detected",
            input_text=message,
            output_text=None,
            customer_id=customer_id
        )
        invoice_response = check_invoice(customer_id, message, generate_fn)
        log_event(
            agent="billing_agent",
            action="invoice_response",
            input_text=message,
            output_text=invoice_response,
            customer_id=customer_id
        )
        return {
            "answer": invoice_response,
            "agent": "billing_agent",
            "sources": [],
            "escalate": False
        }

    refund_keywords = ["refund", "credit", "money back", "cancel", "cancellation", "charged twice", "duplicate"]
    is_refund_request = any(kw in message.lower() for kw in refund_keywords)

    if is_refund_request:
        log_event(
            agent="billing_agent",
            action="refund_request_detected",
            input_text=message,
            output_text=None,
            customer_id=customer_id
        )
        refund_response = check_refund_eligibility(customer_id, message, generate_fn)
        log_event(
            agent="billing_agent",
            action="refund_eligibility_response",
            input_text=message,
            output_text=refund_response,
            customer_id=customer_id
        )
        return {
            "answer": refund_response,
            "agent": "billing_agent",
            "sources": [],
            "escalate": "escalat" in refund_response.lower()
        }

    log_event(
        agent="billing_agent",
        action="rag_search",
        input_text=message,
        output_text=None,
        customer_id=customer_id
    )

    rag_result = rag_search(message, top_k=3)
    context = rag_result["context"] if rag_result["found"] else "No relevant documents found."

    log_event(
        agent="billing_agent",
        action="rag_result",
        input_text=message,
        output_text=context[:200],
        customer_id=customer_id,
        rag_sources=rag_result.get("sources", [])
    )

    system_prompt = BILLING_SYSTEM_PROMPT.format(context=context)
    response = generate_fn(prompt=message, system_prompt=system_prompt)

    policy_result = check_policy(
        action=response,
        context=f"Customer query: {message}",
        generate_fn=generate_fn
    )

    if not policy_result["allowed"] and policy_result["severity"] == "block":
        log_event(
            agent="billing_agent",
            action="policy_violation",
            input_text=message,
            output_text=response,
            customer_id=customer_id,
            policy_check=policy_result
        )
        return {
            "answer": "I am unable to provide that information. Please contact our support team directly.",
            "agent": "billing_agent",
            "sources": [],
            "escalate": True
        }

    escalate = any(phrase in response.lower() for phrase in [
        "let me escalate",
        "i do not have enough information",
        "i don't have enough information",
        "requires escalation",
        "connect you with our team"
    ])

    log_event(
        agent="billing_agent",
        action="response_generated",
        input_text=message,
        output_text=response,
        customer_id=customer_id,
        policy_check=policy_result,
        rag_sources=rag_result.get("sources", []),
        metadata={
            "escalate": escalate,
            "customer_role": customer.get("role"),
            "subscriptions": customer.get("subscriptions")
        }
    )

    return {
        "answer": response,
        "agent": "billing_agent",
        "sources": rag_result.get("sources", []),
        "escalate": escalate
    }