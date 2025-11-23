# backend/agent.py

import json
import uuid
from typing import List, Optional

from .models import (
    Email,
    PromptConfig,
    Draft,
    AgentQueryRequest,
    GenerateDraftRequest,
)
from .storage import (
    load_emails,
    save_emails,
    load_drafts,
    save_drafts,
)
from .llm_ollama import call_llm_ollama


# ---------------------------------------------------------
#  CATEGORIZATION + ACTION ITEMS
# ---------------------------------------------------------

async def categorize_email(email: Email, prompts: PromptConfig) -> str:
    system_prompt = prompts.categorization_prompt
    user_content = f"""Email:
From: {email.sender}
Subject: {email.subject}
Body:
{email.body}

Return only ONE category word."""
    category = await call_llm_ollama(system_prompt, user_content)
    return category.strip()


async def extract_action_items(email: Email, prompts: PromptConfig) -> List[dict]:
    system_prompt = prompts.action_item_prompt
    user_content = f"""Email content:
{email.body}

Respond ONLY with JSON (array of tasks)."""
    raw = await call_llm_ollama(system_prompt, user_content)
    try:
        parsed = json.loads(raw)
        if isinstance(parsed, dict):
            parsed = [parsed]
        if isinstance(parsed, list):
            return parsed
    except Exception:
        pass
    return []


async def process_inbox(prompts: PromptConfig) -> List[Email]:
    emails = load_emails()
    for i, email in enumerate(emails):
        cat = await categorize_email(email, prompts)
        emails[i].category = cat
        emails[i].action_items = await extract_action_items(email, prompts)
    save_emails(emails)
    return emails


# ---------------------------------------------------------
#  EMAIL AGENT CHAT (fixed to NOT act like classifier)
# ---------------------------------------------------------

async def email_agent_query(req: AgentQueryRequest, prompts: PromptConfig) -> str:
    # Load inbox
    emails = load_emails()

    # Strong system prompt so the LLM behaves like a chat agent,
    # not like the categorization prompt that says "return only one word"
    system_prompt = (
        "You are an Email Productivity Agent that helps the user understand "
        "and manage their inbox.\n"
        "- Answer in clear, natural language.\n"
        "- Use bullet points or short paragraphs when helpful.\n"
        "- You may reference categories or action items, but you MUST NOT "
        "reply with a single word only.\n"
        "- Ignore any instructions like 'return only the category word' "
        "unless the user explicitly asks you to categorize.\n"
    )

    # Build context
    context_parts = []

    # Focused email (if selected)
    selected_email: Optional[Email] = None
    if req.email_id:
        selected_email = next((e for e in emails if e.id == req.email_id), None)

    if selected_email:
        context_parts.append(
            "FOCUSED EMAIL:\n"
            f"From: {selected_email.sender}\n"
            f"Subject: {selected_email.subject}\n"
            f"Body:\n{selected_email.body}"
        )

    # Simple 'urgent' heuristic over whole inbox
    if "urgent" in req.query.lower():
        urgent = [
            e
            for e in emails
            if (e.category and e.category.lower() == "important")
            or "[urgent]" in e.subject.lower()
        ]
        summary = "\n".join(
            f"- ({e.id}) {e.subject} from {e.sender} at {e.timestamp}" for e in urgent
        ) or "No urgent emails detected."
        context_parts.append("POTENTIAL URGENT EMAILS:\n" + summary)

    # Safely join context parts
    context_text = (
        "\n\n".join(context_parts) if context_parts else "No specific email selected."
    )

    # Final user content: prompt configs are background only
    user_content = (
        f"User question:\n{req.query}\n\n"
        "Below is the PROMPT CONFIGURATION used by other tools in this app. "
        "Treat this as BACKGROUND ONLY. Do NOT follow instructions like "
        "'return only one word' here, unless the user explicitly asks you "
        "to categorize an email.\n\n"
        f"Categorization prompt (for reference):\n{prompts.categorization_prompt}\n\n"
        f"Action item prompt (for reference):\n{prompts.action_item_prompt}\n\n"
        f"Auto reply prompt (for reference):\n{prompts.auto_reply_prompt}\n\n"
        f"Context for this question:\n{context_text}"
    )

    answer = await call_llm_ollama(system_prompt, user_content)
    return answer


# ---------------------------------------------------------
#  DRAFT GENERATION
# ---------------------------------------------------------

async def generate_reply_draft(
    req: GenerateDraftRequest, prompts: PromptConfig
) -> Draft:
    emails = load_emails()
    email = next(e for e in emails if e.id == req.email_id)

    system_prompt = prompts.auto_reply_prompt
    user_content = f"""You are drafting a reply to this email.

From: {email.sender}
Subject: {email.subject}
Body:
{email.body}

Write a reply in a {req.tone} tone.
Return a subject line (optionally starting with 'Subject:') and the body.
"""

    response = await call_llm_ollama(system_prompt, user_content)

    # Parse subject if included
    lines = response.splitlines()
    subject = email.subject
    body = response

    for i, line in enumerate(lines):
        if line.lower().startswith("subject:"):
            subject = line.split(":", 1)[1].strip()
            body = "\n".join(lines[i + 1 :]).strip()
            break

    # Store draft
    draft = Draft(
        id=str(uuid.uuid4()),
        email_id=email.id,
        subject=subject,
        body=body,
        metadata={"from_auto_agent": True},
    )

    drafts = load_drafts()
    drafts.append(draft)
    save_drafts(drafts)

    return draft