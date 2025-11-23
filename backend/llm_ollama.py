import httpx

OLLAMA_URL = "http://localhost:11434/api/chat"


async def call_llm_ollama(
    system_prompt: str,
    user_content: str,
    model: str = "llama3",
) -> str:
    """
    Calls a local Ollama model using the /api/chat endpoint.
    Make sure 'ollama serve' is running and the model is pulled.
    """
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
        "stream": False,
    }

    async with httpx.AsyncClient(timeout=120) as client:
        resp = await client.post(OLLAMA_URL, json=payload)
        resp.raise_for_status()
        data = resp.json()
        return data["message"]["content"].strip()