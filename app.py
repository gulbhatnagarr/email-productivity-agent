# app.py

import streamlit as st
import requests

API_BASE = "http://localhost:8000"  # FastAPI backend URL

st.set_page_config(page_title="Email Productivity Agent", layout="wide")

st.title("📧 Prompt-Driven Email Productivity Agent")


# ---- small HTTP helpers ----
def api_get(path: str):
    resp = requests.get(API_BASE + path)
    resp.raise_for_status()
    return resp.json()


def api_post(path: str, payload=None):
    resp = requests.post(API_BASE + path, json=payload)
    resp.raise_for_status()
    return resp.json()


def api_put(path: str, payload=None):
    resp = requests.put(API_BASE + path, json=payload)
    resp.raise_for_status()
    return resp.json()


# ================================================================
#        SIDEBAR: PROMPT BRAIN (User-defined prompts)
# ================================================================

st.sidebar.header("🧠 Prompt Brain — Editable Prompts")

# load prompts
prompts = api_get("/prompts")

cat_prompt = st.sidebar.text_area(
    "Categorization Prompt",
    value=prompts["categorization_prompt"],
    height=120,
)

ai_prompt = st.sidebar.text_area(
    "Action Item Extraction Prompt",
    value=prompts["action_item_prompt"],
    height=120,
)

reply_prompt = st.sidebar.text_area(
    "Auto-Reply Draft Prompt",
    value=prompts["auto_reply_prompt"],
    height=120,
)

if st.sidebar.button("💾 Save Prompts"):
    updated = {
        "categorization_prompt": cat_prompt,
        "action_item_prompt": ai_prompt,
        "auto_reply_prompt": reply_prompt,
    }
    api_put("/prompts", updated)
    st.sidebar.success("Prompts updated successfully!")


# ================================================================
#                 MAIN TABS: Inbox | Agent | Drafts
# ================================================================

tab_inbox, tab_agent, tab_drafts = st.tabs([
    "📥 Inbox",
    "🤖 Email Agent",
    "📝 Drafts"
])


# ================================================================
#                               INBOX TAB
# ================================================================

with tab_inbox:
    st.subheader("📥 Your Inbox")

    col1, col2 = st.columns([1, 3])

    with col1:
        if st.button("⚡ Process Inbox (Categorize + Extract Tasks)"):
            with st.spinner("Running emails through LLM via backend…"):
                api_post("/emails/process")
            st.success("Inbox processed successfully!")

    # load inbox
    emails = api_get("/emails")

    if not emails:
        st.warning("No emails found. Ensure mock_inbox.json exists in /data/")
    else:
        ids = [e["id"] for e in emails]

        selected_id = st.selectbox(
            "Select an Email",
            options=ids,
            format_func=lambda eid: next(e for e in emails if e["id"] == eid)["subject"]
        )
        email = next(e for e in emails if e["id"] == selected_id)

        with col2:
            st.markdown(f"**From:** {email['sender']}")
            st.markdown(f"**Subject:** {email['subject']}")
            st.markdown(f"**Timestamp:** {email['timestamp']}")
            st.markdown(f"**Category:** `{email.get('category') or 'Not processed'}`")

            st.markdown("### Body")
            st.write(email["body"])

            st.markdown("### Extracted Action Items")
            st.json(email.get("action_items") or [])


# ================================================================
#                             EMAIL AGENT TAB
# ================================================================

with tab_agent:
    st.subheader("🤖 Email Agent — Ask Anything About Your Inbox")

    emails = api_get("/emails")

    email_id = None

    if emails:
        email_options = ["None"] + [e["id"] for e in emails]
        selected = st.selectbox(
            "Email context (optional)",
            options=email_options,
            format_func=lambda eid: (
                "None" if eid == "None"
                else next(e for e in emails if e["id"] == eid)["subject"]
            )
        )

        if selected != "None":
            email_id = selected

    user_query = st.text_area(
        "Ask the agent:",
        placeholder="Examples: 'Summarize this email', 'What tasks do I have today?', 'Show me all urgent emails'",
        height=120
    )

    if st.button("💬 Ask Agent"):
        if not user_query.strip():
            st.warning("Please type a question.")
        else:
            with st.spinner("Thinking…"):
                payload = {"query": user_query, "email_id": email_id}
                resp = api_post("/agent/query", payload)

            st.markdown("### Agent Response")
            st.write(resp["answer"])


# ================================================================
#                              DRAFTS TAB
# ================================================================

with tab_drafts:
    st.subheader("📝 Draft Generation & Saved Drafts")

    emails = api_get("/emails")

    if emails:
        reply_to = st.selectbox(
            "Select email to draft a reply for:",
            options=[e["id"] for e in emails],
            format_func=lambda eid: next(e for e in emails if e["id"] == eid)["subject"]
        )

        tone = st.text_input("Tone (e.g., 'friendly', 'formal', 'professional')", value="professional and friendly")

        if st.button("✉️ Generate Reply Draft"):
            with st.spinner("Generating draft with LLM…"):
                payload = {"email_id": reply_to, "tone": tone}
                resp = api_post("/drafts/generate", payload)
            st.success("Draft created!")

    drafts = api_get("/drafts")

    st.markdown("### Saved Drafts")

    if not drafts:
        st.info("No drafts generated yet.")
    else:
        for d in drafts:
            st.markdown(f"**Draft ID:** `{d['id']}`")
            st.markdown(f"**Email ID:** `{d.get('email_id') or 'N/A'}`")
            st.markdown(f"**Subject:** {d['subject']}")

            st.text_area(
                label="Draft Body (editable locally)",
                value=d["body"],
                key=f"draft_{d['id']}",
                height=150
            )

            st.markdown("---")