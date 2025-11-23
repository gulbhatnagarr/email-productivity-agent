from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from typing import List

from .models import (
    Email, PromptConfig, Draft,
    AgentQueryRequest, AgentQueryResponse,
    GenerateDraftRequest, GenerateDraftResponse
)
from .storage import (
    load_emails, save_emails,
    load_prompts, save_prompts,
    load_drafts
)
from .agent import process_inbox, email_agent_query, generate_reply_draft

app = FastAPI(title="Email Productivity Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # for dev; restrict in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"status": "ok", "message": "Email Productivity Agent backend is running"}


# ---------- Prompts ----------

@app.get("/prompts", response_model=PromptConfig)
async def get_prompts():
    return load_prompts()


@app.put("/prompts", response_model=PromptConfig)
async def update_prompts(prompts: PromptConfig):
    save_prompts(prompts)
    return prompts


# ---------- Emails / Inbox ----------

@app.get("/emails", response_model=List[Email])
async def get_emails():
    return load_emails()


@app.post("/emails/process", response_model=List[Email])
async def process_emails():
    prompts = load_prompts()
    return await process_inbox(prompts)


# ---------- Email Agent Chat ----------

@app.post("/agent/query", response_model=AgentQueryResponse)
async def agent_query(req: AgentQueryRequest):
    prompts = load_prompts()
    answer = await email_agent_query(req, prompts)
    return AgentQueryResponse(answer=answer)


# ---------- Drafts ----------

@app.get("/drafts", response_model=List[Draft])
async def get_drafts():
    return load_drafts()


@app.post("/drafts/generate", response_model=GenerateDraftResponse)
async def generate_draft(req: GenerateDraftRequest):
    prompts = load_prompts()
    draft = await generate_reply_draft(req, prompts)
    return GenerateDraftResponse(draft=draft)