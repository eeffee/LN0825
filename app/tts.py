# app/tts.py
# -----------------------------
# ElevenLabs TTS. Returns MP3 bytes for a short reply.
# If you don't have ELEVENLABS keys yet, we can fallback later to Twilio <Say>.

from .config import settings
import httpx

ELEVEN_TTS_URL = "https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"

async def synthesize(text: str) -> bytes:
    """Synthesize text to MP3 via ElevenLabs."""
    if not settings.el_key or not settings.el_voice:
        # If keys/voice are missing, raise a clear error so you know what to fix.
        raise RuntimeError("Missing ELEVENLABS_API_KEY or ELEVENLABS_VOICE_ID")
    headers = {
        "xi-api-key": settings.el_key,
        "accept": "audio/mpeg",
        "content-type": "application/json",
    }
    payload = {
        "text": text,
        "model_id": "eleven_monolingual_v1",
        "voice_settings": {"stability": 0.4, "similarity_boost": 0.7},
    }
    url = ELEVEN_TTS_URL.format(voice_id=settings.el_voice)
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(url, headers=headers, json=payload)
        r.raise_for_status()
        return r.content
    
# TO TEST:
#python - <<'PY'
#import asyncio
#from app.tts import synthesize
#async def run():
#    try:
#        audio = await synthesize("Hello from ElevenLabs TTS!")
#        print("Got audio bytes:", len(audio))
#    except Exception as e:
#        print("Error:", e)
#asyncio.run(run())
#PY
