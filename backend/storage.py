# backend/storage.py

import json
from pathlib import Path
from typing import List

from .models import Email, PromptConfig, Draft

DATA_DIR = Path("data")
INBOX_PATH = DATA_DIR / "mock_inbox.json"
PROMPTS_PATH = DATA_DIR / "prompts.json"
DRAFTS_PATH = DATA_DIR / "drafts.json"


def load_emails() -> List[Email]:
    if not INBOX_PATH.exists():
        return []
    with open(INBOX_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    return [Email(**e) for e in data]


def save_emails(emails: List[Email]):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(INBOX_PATH, "w", encoding="utf-8") as f:
        json.dump([e.dict() for e in emails], f, indent=2, ensure_ascii=False)


def load_prompts() -> PromptConfig:
    if not PROMPTS_PATH.exists():
        default = {
            "categorization_prompt": (
                "You are an email classifier. Categorize into exactly one of: "
                "Important, Newsletter, Spam, To-Do.\n"
                "Return only the category word."
            ),
            "action_item_prompt": (
                "Extract tasks from the email as a JSON array like:\n"
                "[{\"task\": \"...\", \"deadline\": \"...\"}]\n"
                "If no tasks, return []. Respond with valid JSON only."
            ),
            "auto_reply_prompt": (
                "You draft polite email replies.\n"
                "- Be concise and professional.\n"
                "- Mirror the sender's tone.\n"
                "- For meeting requests, confirm and ask for an agenda.\n"
                "Optionally include a line starting with 'Subject:' for the subject."
            ),
        }
        return PromptConfig(**default)
    with open(PROMPTS_PATH, "r", encoding="utf-8") as f:
        return PromptConfig(**json.load(f))


def save_prompts(prompts: PromptConfig):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(PROMPTS_PATH, "w", encoding="utf-8") as f:
        json.dump(prompts.dict(), f, indent=2, ensure_ascii=False)


def load_drafts() -> List[Draft]:
    if not DRAFTS_PATH.exists():
        return []
    with open(DRAFTS_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    return [Draft(**d) for d in data]


def save_drafts(drafts: List[Draft]):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(DRAFTS_PATH, "w", encoding="utf-8") as f:
        json.dump([d.dict() for d in drafts], f, indent=2, ensure_ascii=False)