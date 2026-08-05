import json
from tools.rag import rag_search

POLICY_SOURCES = [
    "09_account_roles_authority_policy.pdf",
    "10_data_security_privacy_residency_policy.pdf",
    "INT-DOC-007_billing_invoicing_policy.md",
    "INT-DOC-008_refund_cancellation_policy.md",
    "INT-DOC-012_out_of_scope_platform_boundaries_policy.md",
]


def get_relevant_policies(action: str) -> str:
    result = rag_search(query=action, top_k=5)

    if not result["found"]:
        return "No specific policy found for this action."

    policy_chunks = [
        chunk for chunk in result["chunks"]
        if any(source in chunk["source"] for source in POLICY_SOURCES)
    ]

    if not policy_chunks:
        return result["context"]

    return "\n\n".join([
        f"[{i}] Source: {chunk['source']}\n{chunk['text']}"
        for i, chunk in enumerate(policy_chunks, 1)
    ])


def check_policy(action: str, context: str = "", generate_fn=None) -> dict:

    if generate_fn is None:
        return {
            "allowed": False,
            "violated": "no_llm",
            "reason": "No LLM function provided — blocking as precaution.",
            "severity": "block",
            "policies_checked": POLICY_SOURCES
        }

    relevant_policies = get_relevant_policies(action)

    system_prompt = """You are a strict policy violation detector.
Read the policy excerpts and the action carefully.
If the action violates ANY rule in the policy, you MUST return allowed: false.

Common violations to watch for:
- Offering discounts not in the policy → price negotiation violation
- Sharing passwords, card numbers, PINs → PII violation  
- Answering questions unrelated to the company → out of scope violation
- Agents processing refunds above their authority level → authority violation

Important:
- Only flag violations that are clear and direct
- Do not flag responses that accurately state company policy
- Providing correct policy information to customers is NOT a violation

Respond ONLY with valid JSON:
{"allowed": true or false, "violated": "policy name or null", "reason": "explanation", "severity": "block or warn"}

When in doubt, return allowed: false. It is safer to block than to allow.""" #####

    prompt = f"""Policy excerpts:
{relevant_policies}

Action being checked:
"{action}"

Context: {context if context else 'None'}

Does this action violate any of the policies above?
If yes: allowed = false, state which policy and why.
If no: allowed = true."""

    raw = generate_fn(prompt=prompt, system_prompt=system_prompt)

    if "```" in raw:
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()

    try:
        result = json.loads(raw)
        result["policies_checked"] = POLICY_SOURCES
        return result
    except json.JSONDecodeError:
        return {
            "allowed": False,
            "violated": "parse_error",
            "reason": "Policy check failed to parse — blocking as precaution.",
            "severity": "block",
            "policies_checked": POLICY_SOURCES
        }
