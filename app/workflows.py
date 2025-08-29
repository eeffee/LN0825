# app/workflows.py
# -----------------------------
# Thin “emit” functions to call external webhooks (n8n, Slack, etc.).
# We keep call flow resilient (fire-and-forget).

import httpx
from .config import settings

async def emit_booking_created(payload: dict) -> None:
    """POST booking payload to n8n if configured; ignore errors to keep call happy-path."""
    if not settings.n8n_booking_webhook:
        return
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            await client.post(settings.n8n_booking_webhook, json=payload)
    except Exception:
        # Log later (Sentry); do not crash the call.
        pass

# TO TEST:
#python - <<'PY'
#import asyncio
#from app.workflows import emit_booking_created
#async def run():
    #await emit_booking_created({"id":1,"name":"Test"})
    #print("ok (no webhook configured is fine)")
#asyncio.run(run())
#PY