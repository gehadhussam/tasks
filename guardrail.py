import json
from tools.rag import rag_search
from tools.audit_logger import log_event
from tools.policy_check import check_policy

def run_guardrail(response: str, query: str, customer_id: str, agent_name: str, generate_fn) -> dict:

    # policy_result = check_policy(
    #     action=response,
    #     context=f"Customer query: {query}",
    #     generate_fn=generate_fn
    # )

    # if not policy_result["allowed"] and policy_result["severity"] == "block":
    #     log_event(
    #         agent="guardrail",
    #         action="policy_blocked",
    #         input_text=query,
    #         output_text=response,
    #         customer_id=customer_id,
    #         policy_check=policy_result,
    #         metadata={"agent": agent_name}
    #     )
    #     return {
    #         "passed": False,
    #         "response": "I am unable to provide that information. Please contact our support team directly.",
    #         "blocked_by": "policy"
    #     }

    rag_result = rag_search(query, top_k=5)

    if rag_result["found"] and generate_fn:
        prompt = f"""Documents:
{rag_result["context"]}

Response to verify:
{response}

Is this response supported by the documents?
- If response makes claims not in documents → grounded: false
- If response reflects documents accurately → grounded: true
- If response says it doesn't know → grounded: true

Reply only with JSON: {{"grounded": true or false, "reason": "brief explanation"}}"""

        raw = generate_fn(
            prompt=prompt,
            system_prompt="You are a fact-checker. Reply only with valid JSON."
        )

        if "```" in raw:
            raw = raw.split("```")[1].lstrip("json").strip()

        try:
            result = json.loads(raw)
            if not result.get("grounded", True):
                log_event(
                    agent="guardrail",
                    action="hallucination_blocked",
                    input_text=query,
                    output_text=response,
                    customer_id=customer_id,
                    metadata={"agent": agent_name, "reason": result.get("reason")}
                )
                return {
                    "passed": False,
                    "response": "I can only provide information based on verified company documents. Please contact support for more details.",
                    "blocked_by": "groundedness"
                }
        except json.JSONDecodeError:
            pass

    log_event(
        agent="guardrail",
        action="response_approved",
        input_text=query,
        output_text=response,
        customer_id=customer_id,
        metadata={"agent": agent_name}
    )

    return {
        "passed": True,
        "response": response,
        "blocked_by": None
    }