# app/stt.py
# -----------------------------
# Whisper transcription via OpenAI. For PoC we upload a WAV/MP3 file.
# (For real-time streams you'd use websockets/media streams instead.)

from .config import settings
import httpx

OPENAI_AUDIO_URL = "https://api.openai.com/v1/audio/transcriptions"

async def transcribe_wav(bytes_audio: bytes, fname: str = "audio.wav") -> str:
    """Send raw audio bytes to Whisper and return text."""
    headers = {"Authorization": f"Bearer {settings.openai_key}"}
    files = {
        "file": (fname, bytes_audio, "audio/wav"),
        "model": (None, settings.whisper_model),
    }
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(OPENAI_AUDIO_URL, files=files, headers=headers)
        r.raise_for_status()
        return r.json().get("text", "").strip()
    
# TO TEST:
#python - <<'PY'
#import asyncio, httpx
#from app.stt import transcribe_wav

# fetch any small public wav (or load your own file and read bytes)
#async def run():
    #async with httpx.AsyncClient() as c:
        ## replace URL with a tiny WAV you have access to, or skip this quick test
        ## r = await c.get("https://.../sample.wav")
        ## text = await transcribe_wav(r.content)
        #print("STT module imported OK (provide your own WAV to fully test).")
#asyncio.run(run())
#PY