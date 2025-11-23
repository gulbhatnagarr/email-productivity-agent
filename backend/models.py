from pydantic import BaseModel
from typing import List, Optional, Dict


class Email(BaseModel):
    id: str
    sender: str
    subject: str
    body: str
    timestamp: str
    category: Optional[str] = None
    action_items: Optional[List[Dict]] = None
    drafts: Optional[List[str]] = None


class PromptConfig(BaseModel):
    categorization_prompt: str
    action_item_prompt: str
    auto_reply_prompt: str


class Draft(BaseModel):
    id: str
    email_id: Optional[str] = None
    subject: str
    body: str
    metadata: Dict = {}


# ---- API request/response models ----

class AgentQueryRequest(BaseModel):
    query: str
    email_id: Optional[str] = None


class AgentQueryResponse(BaseModel):
    answer: str


class GenerateDraftRequest(BaseModel):
    email_id: str
    tone: Optional[str] = "professional and friendly"


class GenerateDraftResponse(BaseModel):
    draft: Draft