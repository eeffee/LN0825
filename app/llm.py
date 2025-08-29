# app/llm.py
# -----------------------------
# Minimal async wrapper around OpenAI Chat Completions.
# Used for fallback polite replies and (later) tool-calls.

from .config import settings
import httpx

OPENAI_CHAT_URL = "https://api.openai.com/v1/chat/completions"

# System prompt keeps the assistant on-role and concise
SYSTEM_PROMPT = (
    "You are a polite, concise reservation assistant for a Turkish restaurant in London. "
    "Collect: name, phone, date, time, number of guests, and any notes. "
    "Keep answers short, confirm details, and hand over to a human if you cannot proceed."
)

async def chat_completion(messages: list[dict]) -> str:
    """Call OpenAI chat completions and return assistant text."""
    payload = {
        "model": settings.chat_model,
        "messages": messages,
        "temperature": 0.2,
    }
    headers = {"Authorization": f"Bearer {settings.openai_key}"}
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.post(OPENAI_CHAT_URL, json=payload, headers=headers)
        r.raise_for_status()
        data = r.json()
        return data["choices"][0]["message"]["content"].strip()

async def gen_reply(user_text: str, context: dict) -> str:
    """Compose system+user messages and get a short reply."""
    msgs = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Context: {context}\nUser: {user_text}"},
    ]
    return await chat_completion(msgs)
# TO TEST:
#python - <<'PY'
#import asyncio
#from app.llm import gen_reply
#async def run():
#    print(await gen_reply("Hi, what time do you open?", {"hours":"Mon–Sun 11:30–23:00"}))
#asyncio.run(run())
#PY