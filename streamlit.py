# import streamlit as st
# import requests
# from tools.validate_identity import MOCK_CUSTOMERS

# API_URL = "http://127.0.0.1:8000"

# # MUST be first Streamlit command
# st.set_page_config(
#     page_title="Intella Support",
#     page_icon="💬",
#     layout="centered"
# )

# st.title("🤖 Intella Customer Support")
# st.caption("AI-powered support system — Technical · Billing · Escalation")

# # ── Sidebar ──
# with st.sidebar:
#     st.header("Customer Login")
#     customer_id = st.text_input("Customer ID", value="C001")
#     token = st.text_input("Token", value="TOKEN_C001", type="password")

#     st.divider()
#     st.caption("Available customers:")
#     for cid, data in MOCK_CUSTOMERS.items():
#         st.code(f"{cid} / TOKEN_{cid}\n{data['name']} · {data['role']} · {data['status']}")

#     if st.button("Clear Chat"):
#         st.session_state.messages = []
#         st.session_state.session_id = None
#         st.rerun()

# # ── Initialize session state ──
# if "messages" not in st.session_state:
#     st.session_state.messages = []

# if "session_id" not in st.session_state:
#     st.session_state.session_id = f"{customer_id}_{id(st.session_state)}"

# # ── Display chat history ──
# for msg in st.session_state.messages:
#     with st.chat_message(msg["role"]):
#         st.write(msg["content"])
#         if msg.get("metadata"):
#             with st.expander("Details"):
#                 st.json(msg["metadata"])

# # ── Chat input ──
# if prompt := st.chat_input("Ask a question about Intella products..."):

#     st.session_state.messages.append({"role": "user", "content": prompt})
#     with st.chat_message("user"):
#         st.write(prompt)

#     with st.chat_message("assistant"):
#         with st.spinner("Thinking..."):
#             try:
#                 response = requests.post(
#                     f"{API_URL}/support",
#                     json={
#                         "message": prompt,
#                         "customer_id": customer_id,
#                         "token": token,
#                         "session_id": st.session_state.session_id
#                     },
#                     timeout=240
#                 )

#                 if response.status_code == 200:
#                     data = response.json()
#                     answer = data.get("answer", "No response received.")
#                     st.write(answer)

#                     metadata = {
#                         "agent": data.get("agent"),
#                         "category": data.get("category"),
#                         "guardrail_passed": data.get("guardrail_passed"),
#                         "blocked_by": data.get("blocked_by"),
#                         "sources": data.get("sources", [])
#                     }
#                     with st.expander("Response details"):
#                         st.json(metadata)

#                     st.session_state.messages.append({
#                         "role": "assistant",
#                         "content": answer,
#                         "metadata": metadata
#                     })

#                 elif response.status_code == 401:
#                     error_msg = "Authentication failed. Please check your Customer ID and Token."
#                     st.error(error_msg)
#                     st.session_state.messages.append({"role": "assistant", "content": error_msg})

#                 else:
#                     error_msg = f"Error {response.status_code}: {response.text}"
#                     st.error(error_msg)
#                     st.session_state.messages.append({"role": "assistant", "content": error_msg})

#             except requests.exceptions.ConnectionError:
#                 st.error("Cannot connect to the API. Make sure uvicorn is running on port 8000.")
#             except requests.exceptions.Timeout:
#                 st.error("Request timed out. The server is taking too long to respond.")

import streamlit as st
import requests
import traceback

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

API_URL = "http://127.0.0.1:8000"

# ── Debug: test API connection ──
try:
    health = requests.get(f"{API_URL}/health", timeout=5)
    print(f"DEBUG: API health check: {health.status_code} — {health.json()}")
except Exception as e:
    print(f"DEBUG ERROR connecting to API: {e}")

# MUST be first Streamlit command
st.set_page_config(
    page_title="Intella Support",
    page_icon="💬",
    layout="centered"
)

st.title("🤖 Intella Customer Support")
st.caption("AI-powered support system — Technical · Billing · Escalation")

# ── Sidebar ──
with st.sidebar:
    st.header("Customer Login")
    customer_id = st.text_input("Customer ID", value="C001")
    token = st.text_input("Token", value="TOKEN_C001", type="password")

    st.divider()
    st.caption("Available customers:")

    if MOCK_CUSTOMERS:
        for cid, data in MOCK_CUSTOMERS.items():
            st.code(f"{cid} / TOKEN_{cid}\n{data['name']} · {data['role']} · {data['status']}")
    else:
        st.warning("Could not load customer list")

    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.session_state.session_id = None
        st.rerun()

# ── Initialize session state ──
if "messages" not in st.session_state:
    st.session_state.messages = []
    print("DEBUG: Initialized empty messages")

if "session_id" not in st.session_state:
    st.session_state.session_id = f"{customer_id}_{id(st.session_state)}"
    print(f"DEBUG: Created session_id: {st.session_state.session_id}")

# ── Display chat history ──
print(f"DEBUG: Rendering {len(st.session_state.messages)} messages")
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        if msg.get("metadata"):
            with st.expander("Details"):
                st.json(msg["metadata"])

# ── Chat input ──
if prompt := st.chat_input("Ask a question about Intella products..."):
    print(f"DEBUG: User prompt received: {prompt}")

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                print(f"DEBUG: Sending request to {API_URL}/support")
                print(f"DEBUG: customer_id={customer_id}, session_id={st.session_state.session_id}")

                response = requests.post(
                    f"{API_URL}/support",
                    json={
                        "message": prompt,
                        "customer_id": customer_id,
                        "token": token,
                        "session_id": st.session_state.session_id
                    },
                    timeout=240
                )

                print(f"DEBUG: Response status: {response.status_code}")
                print(f"DEBUG: Response body: {response.text[:200]}")

                if response.status_code == 200:
                    data = response.json()
                    answer = data.get("answer", "No response received.")
                    print(f"DEBUG: Answer received: {answer[:100]}")
                    st.write(answer)

                    metadata = {
                        "agent": data.get("agent"),
                        "category": data.get("category"),
                        "guardrail_passed": data.get("guardrail_passed"),
                        "blocked_by": data.get("blocked_by"),
                        "sources": data.get("sources", [])
                    }
                    with st.expander("Response details"):
                        st.json(metadata)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "metadata": metadata
                    })

                elif response.status_code == 401:
                    error_msg = "Authentication failed. Please check your Customer ID and Token."
                    print(f"DEBUG: 401 error — {response.text}")
                    st.error(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})

                else:
                    error_msg = f"Error {response.status_code}: {response.text}"
                    print(f"DEBUG: Unexpected error — {response.status_code}: {response.text}")
                    st.error(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})

            except requests.exceptions.ConnectionError as e:
                print(f"DEBUG ERROR ConnectionError: {e}")
                st.error("Cannot connect to the API. Make sure uvicorn is running on port 8000.")
            except requests.exceptions.Timeout as e:
                print(f"DEBUG ERROR Timeout: {e}")
                st.error("Request timed out. The server is taking too long to respond.")
            except Exception as e:
                print(f"DEBUG ERROR Unexpected: {e}")
                traceback.print_exc()
                st.error(f"Unexpected error: {e}")