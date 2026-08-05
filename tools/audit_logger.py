import json
import os
from datetime import datetime

AUDIT_FILE = "data/audit_trail.json"

def log_event(
    agent: str,
    action: str,
    input_text: str,
    output_text: str,
    customer_id: str = None,
    policy_check: dict = None,
    rag_sources: list = None,
    metadata: dict = None
) -> None:

    entry = {
        "timestamp": datetime.now().isoformat(),
        "agent": agent,
        "action": action,
        "customer_id": customer_id,
        "input": input_text[:500] if input_text else None, 
        "output": output_text[:500] if output_text else None,
        "policy_check": policy_check,
        "rag_sources": rag_sources,
        "metadata": metadata
    }

    # Load existing logs
    logs = []
    if os.path.exists(AUDIT_FILE):
        with open(AUDIT_FILE, "r", encoding="utf-8") as f:
            try:
                logs = json.load(f)
            except json.JSONDecodeError:
                logs = []

    # Append new entry
    logs.append(entry)

    # Save back
    with open(AUDIT_FILE, "w", encoding="utf-8") as f:
        json.dump(logs, f, indent=2, ensure_ascii=False)


def get_logs(
    agent: str = None,
    customer_id: str = None,
    action: str = None,
    limit: int = 50
) -> list:
    """
    Reads and filters the audit trail.

    Parameters:
        agent       — filter by agent name (optional)
        customer_id — filter by customer (optional)
        action      — filter by action type (optional)
        limit       — max number of entries to return (default 50)

    Returns a list of log entries matching the filters.
    """

    if not os.path.exists(AUDIT_FILE):
        return []

    with open(AUDIT_FILE, "r", encoding="utf-8") as f:
        try:
            logs = json.load(f)
        except json.JSONDecodeError:
            return []

    # Apply filters
    if agent:
        logs = [l for l in logs if l.get("agent") == agent]
    if customer_id:
        logs = [l for l in logs if l.get("customer_id") == customer_id]
    if action:
        logs = [l for l in logs if l.get("action") == action]

    # Return most recent first
    return logs[-limit:][::-1]


def clear_logs() -> None:
    """Clears the audit trail — use only for testing/reset."""
    with open(AUDIT_FILE, "w", encoding="utf-8") as f:
        json.dump([], f)
    print("Audit trail cleared.")