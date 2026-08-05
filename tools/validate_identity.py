import json
from tools.rag import rag_search

MOCK_CUSTOMERS = {
    "C001": {
        "name": "Ahmed",
        "email": "ahmed@intella.me",
        "role": "admin",
        "token": "TOKEN_C001",
        "status": "active",
        "subscriptions": ["intellacx", "intellamx"]
    },
    "C002": {
        "name": "Sara",
        "email": "sara@intella.me",
        "role": "agent",
        "token": "TOKEN_C002",
        "status": "active",
        "subscriptions": ["ziila"]
    },
    "C003": {
        "name": "Omar",
        "email": "omar@intella.me",
        "role": "viewer",
        "token": "TOKEN_C003",
        "status": "suspended",
        "subscriptions": ["intellavx"]
    },
    "C004": {
        "name": "Nada",
        "email": "nada@intella.me",
        "role": "owner",
        "token": "TOKEN_C004",
        "status": "active",
        "subscriptions": ["intellavx", "intellacx", "ziila", "intellamx"]
    },
    "C005": {
        "name": "Ali",
        "email": "ali@intella.me",
        "role": "admin",
        "token": "TOKEN_C005",
        "status": "active",
        "subscriptions": ["intellcx"]
    }
}

AGENT_AUTHORITY = {
    "billing_agent": {
        "can_view_invoices": True,
        "can_issue_refunds": False,
        "can_modify_subscription": False,
        "can_view_account": True,
    },
    "technical_agent": {
        "can_view_invoices": False,
        "can_reset_credentials": True,
        "can_view_logs": True,
        "can_view_account": True,
    },
    "escalation_agent": {
        "can_view_invoices": True,
        "can_issue_refunds": True,
        "can_modify_subscription": True,
        "can_view_account": True,
        "can_escalate_to_human": True,
    },
}

IDENTITY_SOURCES = [
    "09_account_roles_authority_policy.pdf",
    "INT-DOC-013_technical_faq_authentication_access.md",
]

def get_identity_policy(query: str) -> str:
    result = rag_search(query=query, top_k=5)

    if not result["found"]:
        return "No identity policy found."

    identity_chunks = [
        chunk for chunk in result["chunks"]
        if any(source in chunk["source"] for source in IDENTITY_SOURCES)
    ]

    if not identity_chunks:
        return result["context"]

    return "\n\n".join([
        f"[{i}] Source: {chunk['source']}\n{chunk['text']}"
        for i, chunk in enumerate(identity_chunks, 1)
    ])


def validate_identity(customer_id: str, token: str, context: str = "", generate_fn=None) -> dict:
    customer = MOCK_CUSTOMERS.get(customer_id)
    if not customer:
        return {
            "valid": False,
            "customer": None,
            "reason": f"Customer ID '{customer_id}' not found."
        }

    if customer["token"] != token:
        return {
            "valid": False,
            "reason": "Authentication token does not match.",
            "risk_level": "high"
        }

    if customer["status"] != "active":
        return {
            "valid": False,
            "reason": f"Account is {customer['status']}. Please contact support.",
            "risk_level": "medium"
        }

    risk_level = "low"

    if generate_fn:
        policy_context = get_identity_policy(
            f"{customer['role']} permissions access rights authority"
        )

        prompt = f"""Based on this policy:
{policy_context}

A verified customer with role '{customer['role']}' is accessing the support system.
Context: {context if context else 'Standard support request'}

What is the risk level of this access? Reply only with JSON:
{{"risk_level": "low/medium/high", "reason": "brief explanation"}}"""

        raw = generate_fn(
            prompt=prompt,
            system_prompt="You are a security risk assessor. The customer identity is already verified. Reply only with valid JSON assessing the risk level of this access."
        )


        if "```" in raw:
            raw = raw.split("```")[1].lstrip("json").strip()

        try:
            result = json.loads(raw)
            risk_level = result.get("risk_level", "low")
        except json.JSONDecodeError:
            risk_level = "low"

    return {
        "valid": True,
        "customer": {
            "id": customer_id,
            "name": customer["name"],
            "email": customer["email"],
            "role": customer["role"],
            "subscriptions": customer["subscriptions"],
            "status": customer["status"]
        },
        "reason": "Identity verified successfully.",
        "risk_level": risk_level
    }

def check_authority(agent_role: str, action: str) -> dict:
    authority = AGENT_AUTHORITY.get(agent_role)
    if not authority:
        return {
            "authorized": False,
            "reason": f"Unknown agent role: '{agent_role}'"
        }

    allowed = authority.get(action, False)
    return {
        "authorized": allowed,
        "reason": f"Agent '{agent_role}' {'is' if allowed else 'is not'} authorized to perform '{action}'."
    }
