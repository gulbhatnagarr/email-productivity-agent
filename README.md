📧 Prompt-Driven Email Productivity Agent
FastAPI + Ollama + Streamlit | Local LLM Email Assistant

An intelligent, customizable Email Productivity Agent that processes emails, categorizes them, extracts tasks, drafts replies, and provides a chat-based inbox assistant — all running entirely locally using Ollama LLMs.

This project includes:

FastAPI backend

Ollama-powered LLM

Streamlit frontend

User-defined prompts to control all behaviour

Mock inbox, action extraction, auto-draft reply generation

Perfect for interviews, assignments, capstone projects, and demonstrating real-world LLM integration.

🚀 Features Overview
🧠 Prompt-Driven Architecture

You fully control the agent’s behavior via editable prompts:

Email Categorization Prompt

Action Item Extraction Prompt

Auto-Reply Draft Prompt

Changing the prompt instantly changes the agent's output.

📥 Inbox Processing

Load a mock inbox from data/mock_inbox.json.

Run categorization via LLM.

Extract tasks in structured JSON.

View results in Streamlit.

🤖 Email Agent (Chat Interface)

Ask natural language questions like:

“Summarize this email”

“What tasks do I need to complete?”

“Show me all urgent emails”

“Explain this email in simple words”

The agent uses:

Inbox content

Selected email

Your prompt configurations

📝 Auto-Draft Reply Generator

Generates subject + body using your Auto-Reply Prompt.

Drafts are saved locally to data/drafts.json.

Nothing is automatically sent — safe for demos.

🖥️ Streamlit Frontend

Three intuitive tabs:

📥 Inbox

🤖 Email Agent

📝 Drafts

Sidebar for editing custom prompt templates.

⚙️ FastAPI Backend

Exposes clean REST endpoints for:

/emails

/emails/process

/prompts

/agent/query

/drafts/generate

All heavy logic (LLM, processing, drafts) is done in the backend.

📂 Project Structure
email-productivity-agent/
│
├── backend/
│   ├── main.py               # FastAPI routes
│   ├── agent.py              # Categorization, extraction, agent chat, drafts
│   ├── llm_ollama.py         # Ollama LLM integration
│   ├── storage.py            # JSON-based storage
│   ├── models.py             # Pydantic models
│
├── data/
│   ├── mock_inbox.json       # Sample emails
│   ├── prompts.json          # Stored prompt configurations
│   └── drafts.json           # Saved drafts
│
├── app.py                    # Streamlit UI
├── requirements.txt
└── README.md

⚙️ Installation & Setup
1️⃣ Clone the repository
git clone https://github.com/<your-username>/email-productivity-agent.git
cd email-productivity-agent

2️⃣ Create virtual environment
Windows:
python -m venv venv
venv\Scripts\activate

Mac/Linux:
python3 -m venv venv
source venv/bin/activate

3️⃣ Install dependencies
pip install -r requirements.txt

4️⃣ Install & start Ollama

Download Ollama → https://ollama.ai

Pull your model:

ollama pull llama3


Start Ollama:

ollama serve

▶️ Running the Project
Start FastAPI backend
uvicorn backend.main:app --reload


Backend will be live at:
👉 http://localhost:8000/

Start Streamlit frontend

Open a new terminal (venv activated):

streamlit run app.py


Frontend runs at:
👉 http://localhost:8501/

🕹️ Usage Guide
Inbox Tab

View all mock emails

Click Process Inbox

LLM assigns:

Category

Extracted action items

Prompt Brain (sidebar)

Modify any prompt:

Categorization rules

Task extraction format

Auto-reply behavior

Click Save Prompts → instantly updates the backend.

Email Agent Tab

Ask questions like:

“Summarize this email”

“Show urgent emails”

“What tasks do I have?”

“Which emails require immediate action?”

Drafts Tab

Select an email

Choose tone

Click Generate Draft

Draft appears + saved to JSON

📽️ Demo Video Checklist (5–10 minutes)

Recommended demo flow:

1. Overview of UI
2. Load inbox + process emails

Show categories assigned

Show action items extracted

3. Edit prompts in sidebar

Change wording

Re-run processing → show differences

4. Use Email Agent

“Summarize”

“Explain this email”

“Show urgent emails”

“List all tasks from inbox”

5. Generate reply drafts

Show different tone settings

Highlight stored drafts

📌 Requirements
fastapi
uvicorn[standard]
streamlit
httpx
requests
pydantic

🧠 Future Enhancements

Gmail / Outlook API support

Vector embeddings for long email threads

Multi-email summarization

Persistent DB (SQLite, PostgreSQL)

User login & multi-user inboxes

👨‍💻 Author

Built by <Gul Bhatnagar>
GitHub: https://github.com/gulbhatnagarr
Email: <bhatnagar.gul@gmail.com>

📝 License

MIT License