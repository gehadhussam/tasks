from tools.audit_logger import log_event
from agents.technical_support import run as technical_agent_run
from agents.billing import run as billing_agent_run
from agents.escalation import run as escalation_agent_run

def general_responses(message: str, customer: dict, generate_fn) -> dict:
    name = customer.get("name", "there").split()[0]

    prompt = f"""The customer said: "{message}"

Respond in a friendly, professional way as Intella's AI support assistant.
Greet them by their first name: {name}
Let them know you can help with technical issues, billing questions, or account support.
Keep it brief — 2-3 sentences maximum."""

    response = generate_fn(
        prompt=prompt,
        system_prompt="You are a friendly AI support assistant for Intella. Be warm, professional, and brief."
    )

    return {
        "answer": response,
        "agent": "orchestrator",
        "sources": [],
        "category": "general",
        "escalate": False,
        "human_required": False
    }

def classify_request(message: str, generate_fn) -> str:
    """
    Asks the LLM to classify the customer request into a category.
    Returns: "technical", "billing", or "escalation"
    """
    prompt = f"""Classify this customer support message into exactly one category:
- technical: API issues, setup, configuration, authentication, dashboard, features
- billing: invoices, pricing, subscriptions, payments, refunds
- escalation: complaints, legal concerns, unresolved issues, anything urgent
- general: only greetings like hello, hi, good morning, and thank you

Examples:
- "what are intella products" → technical
- "how do I use X" → technical  
- "what is X" → technical
- "hi" → general
- "hello" → general
- "thanks" → general


Message: "{message}"

Reply with only one word: technical, billing, or escalation"""

    category = generate_fn(
        prompt=prompt,
        system_prompt="You are a request classifier. Reply with only one word."
    ).strip().lower()

    if category not in ["technical", "billing", "escalation", "general"]:
        category = "technical" #default

    return category


def orchestrate(message: str, customer_id: str, identity: dict, generate_fn) -> dict:
    customer = identity.get("customer", {})

    category = classify_request(message, generate_fn)

    log_event(
        agent="orchestrator",
        action="request_classified",
        input_text=message,
        output_text=category,
        customer_id=customer_id,
        metadata={"category": category}
    )

    if category == "technical":
        result = technical_agent_run(
            message=message,
            customer=customer,
            generate_fn=generate_fn
        )

    elif category == "billing":
        result = billing_agent_run(
            message=message,
            customer=customer,
            generate_fn=generate_fn
        )

    elif category == "escalation":
        result = escalation_agent_run(
            message=message,
            customer=customer,
            generate_fn=generate_fn
        )

    elif category == "general":
        result = general_responses(message, customer, generate_fn)

    if result.get("escalate") and category not in ["escalation", "general"]:
        log_event(
            agent="orchestrator",
            action="escalation_triggered",
            input_text=message,
            output_text=f"Escalating from {category} agent",
            customer_id=customer_id,
            metadata={"original_category": category}
        )
        result = escalation_agent_run(
            message=message,
            customer=customer,
            generate_fn=generate_fn
        )

    log_event(
        agent="orchestrator",
        action="routed_to_agent",
        input_text=message,
        output_text=result["answer"],
        customer_id=customer_id,
        metadata={
            "category": category,
            "agent_used": result["agent"],
            "escalate": result.get("escalate", False),
            "human_required": result.get("human_required", False)
        }
    )

    return {
        "answer": result["answer"],
        "agent": result["agent"],
        "sources": result.get("sources", []),
        "category": category,
        "escalate": result.get("escalate", False),
        "human_required": result.get("human_required", False)
    }