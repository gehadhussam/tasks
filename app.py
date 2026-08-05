from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
from dotenv import load_dotenv
from groq import Groq
import os

load_dotenv()

app = FastAPI(title="Intella Multi-Agent Support System")

groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))
GROQ_MODEL = "llama-3.3-70b-versatile"
print("Groq client ready.")


def generate_text(prompt: str, system_prompt: str = "") -> str:
    response = groq_client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        temperature=0.1,
        max_tokens=500
    )
    return response.choices[0].message.content


class SupportRequest(BaseModel):
    message: str
    customer_id: str
    token: str
    session_id: Optional[str] = None

class GenerateRequest(BaseModel):
    prompt: str
    system_prompt: str = "You are a helpful assistant."
    max_new_tokens: int = 500
    temperature: float = 0.1

class ValidateRequest(BaseModel):
    customer_id: str
    token: str
    context: str = ""


#Endpoints
@app.get("/health")
def health():
    return {
        "status": "ok",
        "model": GROQ_MODEL,
        "provider": "groq"
    }


@app.post("/generate")
def generate(request: GenerateRequest):
    from tools.rag import rag_search

    rag_result = rag_search(request.prompt, top_k=5)
    context = rag_result["context"] if rag_result["found"] else "No relevant documents found."

    system_prompt_with_context = f"""{request.system_prompt}

Use this context to answer:
{context}"""

    result = generate_text(
        prompt=request.prompt,
        system_prompt=system_prompt_with_context
    )

    return {
        "generated_text": result,
        "sources": rag_result.get("sources", []),
        "found": rag_result["found"]
    }


@app.post("/validate")
def validate(request: ValidateRequest):
    from tools.validate_identity import validate_identity
    from tools.audit_logger import log_event           

    result = validate_identity(
        customer_id=request.customer_id,
        token=request.token,
        context=request.context,
        generate_fn=generate_text
    )

    log_event(
        agent="identity_validator",
        action="validate_identity",
        input_text=f"customer_id: {request.customer_id}",
        output_text=result.get("reason", ""),
        customer_id=request.customer_id,
        metadata={"risk_level": result.get("risk_level")}
    )

    if not result["valid"]:
        raise HTTPException(status_code=401, detail=result["reason"])

    return result


@app.post("/support")
def support(request: SupportRequest):
    from tools.validate_identity import validate_identity
    from tools.audit_logger import log_event
    from orchestrator import orchestrate
    from guardrail import run_guardrail

    identity = validate_identity(
        customer_id=request.customer_id,
        token=request.token,
        generate_fn=generate_text
    )

    if not identity["valid"]:
        log_event(
            agent="orchestrator",
            action="identity_failed",
            input_text=request.message,
            output_text=identity["reason"],
            customer_id=request.customer_id
        )
        raise HTTPException(status_code=401, detail=identity["reason"])

    log_event(
        agent="orchestrator",
        action="incoming_request",
        input_text=request.message,
        output_text=None,
        customer_id=request.customer_id,
        metadata={"session_id": request.session_id}
    )

    agent_result = orchestrate(
        message=request.message,
        customer_id=request.customer_id,
        identity=identity,
        generate_fn=generate_text
    )

    if agent_result.get("category") == "general":
        guardrail_result = {
            "passed": True,
            "response": agent_result["answer"],
            "blocked_by": None
        }
    else:
        guardrail_result = run_guardrail(
            response=agent_result["answer"],
            query=request.message,
            customer_id=request.customer_id,
            agent_name=agent_result["agent"],
            generate_fn=generate_text
        )

    log_event(
        agent="orchestrator",
        action="final_response",
        input_text=request.message,
        output_text=guardrail_result["response"],
        customer_id=request.customer_id,
        metadata={
            "agent_used": agent_result.get("agent"),
            "sources": agent_result.get("sources"),
            "guardrail_passed": guardrail_result["passed"],
            "blocked_by": guardrail_result.get("blocked_by")
        }
    )

    return {
        "answer": guardrail_result["response"],
        "agent": agent_result["agent"],
        "category": agent_result.get("category"),
        "sources": agent_result.get("sources", []),
        "guardrail_passed": guardrail_result["passed"],
        "blocked_by": guardrail_result.get("blocked_by")
    }


@app.get("/audit-log")
def audit_log(
    agent: str = None,
    customer_id: str = None,
    action: str = None,
    limit: int = 50
):
    from tools.audit_logger import get_logs

    logs = get_logs(
        agent=agent,
        customer_id=customer_id,
        action=action,
        limit=limit
    )
    return {
        "total": len(logs),
        "filters": {
            "agent": agent,
            "customer_id": customer_id,
            "action": action,
            "limit": limit
        },
        "logs": logs
    }