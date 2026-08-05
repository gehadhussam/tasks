from tools.rag import rag_search
from tools.audit_logger import log_event
from tools.validate_identity import check_authority
from tools.policy_check import check_policy

ESCALATION_SYSTEM_PROMPT = """You are a senior support specialist for Intella, a B2B SaaS company specializing in Arabic speech intelligence solutions.

You handle cases that billing and technical agents could not resolve.

Your responsibilities:
- Handle complex complaints and unresolved issues
- Manage legal concerns and compliance questions
- Process authorized refunds and subscription modifications
- Coordinate human handoff when necessary
- Acknowledge customer frustration professionally

Rules:
- Answer ONLY using the provided context from company documents
- If the answer is not in the context say: I will connect you with our team directly
- Never make promises outside of what the policy allows
- For legal threats or data breach concerns — immediately inform the customer you are escalating to the relevant team
- Be clear about what actions you are taking and expected timelines
- Always acknowledge the customer's concern before responding

Retrieved Context:
{context}
"""

TOOLS = [
    {
        "name": "rag_search",
        "description": "Search company knowledge base for policies, documentation, and procedures relevant to complex cases.",
        "parameters": {
            "query": "string — the search query",
            "top_k": "integer — number of results, default 5"
        },
        "when_to_use": "Use for any question requiring policy or documentation reference"
    },
    {
        "name": "process_refund",
        "description": "Process an authorized refund for a customer — only available to escalation agent.",
        "parameters": {
            "customer_id": "string — customer ID",
            "amount": "string — refund amount or type",
            "reason": "string — reason for refund"
        },
        "when_to_use": "Use when refund has been verified as eligible and is within escalation agent authority"
    },
    {
        "name": "flag_legal_concern",
        "description": "Flag a case as containing legal threats or compliance concerns for immediate human review.",
        "parameters": {
            "customer_id": "string — customer ID",
            "concern": "string — description of the legal or compliance concern"
        },
        "when_to_use": "Use when customer mentions legal action, data breach, or regulatory concerns"
    },
    {
        "name": "escalate_to_human",
        "description": "Flag a case for immediate human agent handoff.",
        "parameters": {
            "customer_id": "string — customer ID",
            "reason": "string — why human handoff is needed",
            "priority": "string — low, medium, or high"
        },
        "when_to_use": "Use when case cannot be resolved by any AI agent"
    },
    {
        "name": "check_policy",
        "description": "Check if a proposed action violates company policy.",
        "parameters": {
            "action": "string", "context": "string"
        },
        "when_to_use": "Use before taking any sensitive action"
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


#Refund tool
def process_refund(customer_id: str, amount: str, reason: str, generate_fn) -> str:
    """
    Processes an authorized refund by checking policy
    and generating a confirmation response.
    Escalation agent has the highest refund authority.
    """
    query = f"refund policy process {amount} {reason}"
    rag_result = rag_search(query, top_k=3)
    context = rag_result["context"] if rag_result["found"] else "No refund policy found."

    prompt = f"""Process a refund for customer {customer_id}.
Amount/Type: {amount}
Reason: {reason}

Based on this refund policy:
{context}

Confirm the refund is being processed and provide:
1. Confirmation of what is being refunded
2. Expected timeline for the refund
3. Any reference number or next steps for the customer"""

    return generate_fn(
        prompt=prompt,
        system_prompt="You are a senior billing specialist processing an authorized refund. Be clear, professional, and provide specific timelines based on the policy."
    )


def flag_legal_concern(customer_id: str, concern: str) -> str:
    log_event(
        agent="escalation_agent",
        action="legal_concern_flagged",
        input_text=concern,
        output_text="Flagged for legal team review",
        customer_id=customer_id,
        metadata={"priority": "high", "requires_human": True}
    )

    return (
        "I understand this is a serious concern. I have immediately flagged your case "
        "to our legal and compliance team for urgent review. A member of our team will "
        "contact you within 24 hours. Your case reference has been logged."
    )


def escalate_to_human(customer_id: str, reason: str, priority: str = "medium") -> str:
    """
    Flags the case for human agent handoff and logs it.
    """
    log_event(
        agent="escalation_agent",
        action="human_handoff_requested",
        input_text=reason,
        output_text="Case queued for human agent",
        customer_id=customer_id,
        metadata={"priority": priority, "requires_human": True}
    )

    priority_timelines = {
        "high": "within 2 hours",
        "medium": "within 4 business hours",
        "low": "within 1 business day"
    }
    timeline = priority_timelines.get(priority, "within 4 business hours")

    return (
        f"I have escalated your case to one of our senior support specialists "
        f"who will contact you {timeline}. Your case has been logged with high "
        f"priority and all previous context has been passed to the team."
    )


def run(message: str, customer: dict, generate_fn) -> dict:
    customer_id = customer.get("id", "unknown")

    auth = check_authority("escalation_agent", "can_view_account")
    if not auth["authorized"]:
        log_event(
            agent="escalation_agent",
            action="authority_denied",
            input_text=message,
            output_text=auth["reason"],
            customer_id=customer_id
        )
        return {
            "answer": "Unable to process this request. Please contact support directly.",
            "agent": "escalation_agent",
            "sources": [],
            "escalate": False,
            "human_required": True
        }

    legal_keywords = ["legal", "lawyer", "sue", "lawsuit", "court", "gdpr", "data breach",
                      "breach", "compliance", "regulator", "authority", "violation"]
    is_legal_concern = any(kw in message.lower() for kw in legal_keywords)

    if is_legal_concern:
        log_event(
            agent="escalation_agent",
            action="legal_concern_detected",
            input_text=message,
            output_text=None,
            customer_id=customer_id,
            metadata={"priority": "high"}
        )
        response = flag_legal_concern(customer_id, message)
        return {
            "answer": response,
            "agent": "escalation_agent",
            "sources": [],
            "escalate": False,
            "human_required": True
        }

    refund_keywords = ["refund", "money back", "charged twice", "duplicate charge",
                       "want my money", "cancel and refund"]
    is_refund_request = any(kw in message.lower() for kw in refund_keywords)

    if is_refund_request:
        log_event(
            agent="escalation_agent",
            action="refund_request_detected",
            input_text=message,
            output_text=None,
            customer_id=customer_id
        )

        refund_auth = check_authority("escalation_agent", "can_issue_refunds")
        if refund_auth["authorized"]:
            refund_response = process_refund(
                customer_id=customer_id,
                amount="as per policy",
                reason=message,
                generate_fn=generate_fn
            )
            log_event(
                agent="escalation_agent",
                action="refund_processed",
                input_text=message,
                output_text=refund_response,
                customer_id=customer_id
            )
            return {
                "answer": refund_response,
                "agent": "escalation_agent",
                "sources": [],
                "escalate": False,
                "human_required": False
            }

    human_keywords = ["speak to a human", "real person", "human agent",
                      "manager", "supervisor", "this is unacceptable", "complaint"]
    needs_human = any(kw in message.lower() for kw in human_keywords)

    if needs_human:
        priority = "high" if "unacceptable" in message.lower() or "complaint" in message.lower() else "medium"
        response = escalate_to_human(customer_id, message, priority)
        return {
            "answer": response,
            "agent": "escalation_agent",
            "sources": [],
            "escalate": False,
            "human_required": True
        }

    log_event(
        agent="escalation_agent",
        action="rag_search",
        input_text=message,
        output_text=None,
        customer_id=customer_id
    )

    rag_result = rag_search(message, top_k=5)  # more results for complex cases
    context = rag_result["context"] if rag_result["found"] else "No relevant documents found."

    log_event(
        agent="escalation_agent",
        action="rag_result",
        input_text=message,
        output_text=context[:200],
        customer_id=customer_id,
        rag_sources=rag_result.get("sources", [])
    )

    system_prompt = ESCALATION_SYSTEM_PROMPT.format(context=context)
    response = generate_fn(prompt=message, system_prompt=system_prompt)

    policy_result = check_policy(
        action=response,
        context=f"Customer query: {message}",
        generate_fn=generate_fn
    )

    if not policy_result["allowed"] and policy_result["severity"] == "block":
        log_event(
            agent="escalation_agent",
            action="policy_violation",
            input_text=message,
            output_text=response,
            customer_id=customer_id,
            policy_check=policy_result
        )
        human_response = escalate_to_human(customer_id, message, priority="high")
        return {
            "answer": human_response,
            "agent": "escalation_agent",
            "sources": [],
            "escalate": False,
            "human_required": True
        }

    human_required = any(phrase in response.lower() for phrase in [
        "connect you with our team",
        "i will connect you",
        "human agent",
        "senior specialist"
    ])

    log_event(
        agent="escalation_agent",
        action="response_generated",
        input_text=message,
        output_text=response,
        customer_id=customer_id,
        policy_check=policy_result,
        rag_sources=rag_result.get("sources", []),
        metadata={
            "human_required": human_required,
            "customer_role": customer.get("role"),
            "subscriptions": customer.get("subscriptions")
        }
    )

    return {
        "answer": response,
        "agent": "escalation_agent",
        "sources": rag_result.get("sources", []),
        "escalate": False,
        "human_required": human_required
    }