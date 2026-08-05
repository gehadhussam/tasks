from tools.rag import rag_search
from tools.audit_logger import log_event
from tools.validate_identity import check_authority
from tools.policy_check import check_policy
import json

#prompt
TECHNICAL_SYSTEM_PROMPT = """You are a technical support specialist for Intella, a B2B SaaS company specializing in Arabic speech intelligence solutions.

Your responsibilities:
- Troubleshoot API integration issues for IntellaVX, IntelaCX, IntellaMX, and Ziila
- Guide customers through setup and configuration
- Help with authentication and access problems
- Explain platform features and dashboard navigation
- Answer questions about data exports, reports, and dashboard UI

Rules:
- Answer ONLY using the provided context from company documents
- If the answer is not in the context say: I do not have enough information about that, let me escalate this for you
- Never share credentials or grant unauthorized access
- Provide step-by-step instructions for technical guidance
- Account-level changes require escalation — inform the customer
- Do not answer questions unrelated to Intella products and services

Retrieved Context:
{context}
"""

#tools
TOOLS = [
    {
        "name": "rag_search",
        "description": "Search the company knowledge base for technical documentation, API guides, setup instructions, authentication FAQ, and dashboard navigation help.",
        "parameters": {
            "query": "string — the search query",
            "top_k": "integer — number of results, default 3"
        },
        "when_to_use": "Use for any technical question about Intella products"
    },
    {
        "name": "policy_check",
        "description": "Check if a proposed action or response violates company policy.",
        "parameters": {
            "action": "string — the action or response to check",
            "context": "string — additional context"
        },
        "when_to_use": "Use before responding to sensitive requests"
    },
    {
        "name": "validate_identity",
        "description": "Verify customer identity and check their role permissions.",
        "parameters": {
            "customer_id": "string — customer ID",
            "token": "string — auth token"
        },
        "when_to_use": "Use when customer requests account-level actions"
    },
    {
        "name": "log_event",
        "description": "Log an event to the audit trail.",
        "parameters": {
            "agent": "string — agent name",
            "action": "string — what happened",
            "input_text": "string — input",
            "output_text": "string — output"
        },
        "when_to_use": "Use after every significant action"
    },
    {
    "name": "explain_feature",
    "description": "Explain a specific Intella platform feature in plain language with use cases and configuration options.",
    "parameters": {
        "feature_name": "string — the feature to explain e.g. sentiment analysis, speaker diarization"
    },
    "when_to_use": "Use when customer asks what a feature does or how to use it"
    }
]

def explain_feature(feature_name: str, generate_fn) -> str:
    """
    Retrieves documentation about a specific platform feature
    and explains it in plain language.
    """
    query = f"{feature_name} feature how it works configuration use cases"
    rag_result = rag_search(query, top_k=3)
    context = rag_result["context"] if rag_result["found"] else "No documentation found for this feature."

    prompt = f"""The customer wants to understand the '{feature_name}' feature.

Based on this documentation:
{context}

Explain:
1. What this feature does
2. When to use it
3. How to enable or configure it
4. Any limitations or requirements"""

    return generate_fn(
        prompt=prompt,
        system_prompt="You are a technical support specialist. Explain platform features clearly and concisely based only on the provided documentation."
    )

#checking the request
def run(message: str, customer: dict, generate_fn) -> dict:
    customer_id = customer.get("id", "unknown")

    auth = check_authority("technical_agent", "can_view_account")
    if not auth["authorized"]:
        log_event(
            agent="technical_agent",
            action="authority_denied",
            input_text=message,
            output_text=auth["reason"],
            customer_id=customer_id
        )
        return {
            "answer": "I am not authorized to handle this request. Escalating.",
            "agent": "technical_agent",
            "sources": [],
            "escalate": True
        }

    log_event(
        agent="technical_agent",
        action="rag_search",
        input_text=message,
        output_text=None,
        customer_id=customer_id
    )

    rag_result = rag_search(message, top_k=3)
    context = rag_result["context"] if rag_result["found"] else "No relevant documents found."

    log_event(
        agent="technical_agent",
        action="rag_result",
        input_text=message,
        output_text=context[:200],
        customer_id=customer_id,
        rag_sources=rag_result.get("sources", [])
    )

    system_prompt = TECHNICAL_SYSTEM_PROMPT.format(context=context)
    response = generate_fn(prompt=message, system_prompt=system_prompt)

    policy_result = check_policy(
        action=response,
        context=f"Customer query: {message}",
        generate_fn=generate_fn
    )

    if not policy_result["allowed"] and policy_result["severity"] == "block":
        log_event(
            agent="technical_agent",
            action="policy_violation",
            input_text=message,
            output_text=response,
            customer_id=customer_id,
            policy_check=policy_result
        )
        return {
            "answer": "I am unable to provide that information. Please contact support directly.",
            "agent": "technical_agent",
            "sources": [],
            "escalate": True
        }

    log_event(
        agent="technical_agent",
        action="response_generated",
        input_text=message,
        output_text=response,
        customer_id=customer_id,
        policy_check=policy_result,
        rag_sources=rag_result.get("sources", []),
        metadata={
            "customer_role": customer.get("role"),
            "subscriptions": customer.get("subscriptions")
        }
    )

    return {
        "answer": response,
        "agent": "technical_agent",
        "sources": rag_result.get("sources", []),
    }