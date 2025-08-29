# app/main.py
# -----------------------------
# Main FastAPI app with endpoints for health, reservations, and Twilio voice flow.

from fastapi import FastAPI, Depends, Form, HTTPException
from fastapi.responses import Response, StreamingResponse
from sqlalchemy.orm import Session
import io
import httpx

from .config import settings
from .db import Base, engine, get_db
from .models import Reservation
from .schemas import ReservationCreate, ReservationOut
from .nlu import detect_intent, detect_lang, FAQ
from .llm import gen_reply
from .stt import transcribe_wav
from .tts import synthesize
from .telephony import say_twiml, record_and_post_to
from .workflows import emit_booking_created

app = FastAPI(title="Izgara Voice Assistant PoC")

# Create tables on startup (PoC convenience; use Alembic in prod)
@app.on_event("startup")
async def startup():
    Base.metadata.create_all(bind=engine)

@app.get("/health")
async def health():
    """Basic liveness check."""
    return {"status": "ok", "env": settings.app_env}

@app.post("/api/reservations", response_model=ReservationOut)
async def create_reservation(payload: ReservationCreate, db: Session = Depends(get_db)):
    """Programmatically create a reservation (tool-call target)."""
    if payload.guests < 1 or payload.guests > 20:
        raise HTTPException(status_code=400, detail="Party size out of range")

    res = Reservation(**payload.model_dump())
    db.add(res)
    db.commit()
    db.refresh(res)

    # Fire-and-forget notify
    await emit_booking_created({
        "id": res.id,
        "name": res.name,
        "phone": res.phone,
        "guests": res.guests,
        "reservation_time": res.reservation_time.isoformat(),
        "notes": res.notes,
    })
    return res

@app.post("/twilio/voice/incoming")
async def twilio_incoming():
    """
    Twilio hits this when a call arrives.
    We greet, then ask Twilio to record one utterance and POST it to /twilio/voice/process.
    """
    prompt = (
        f"Welcome to {settings.restaurant_name}. After the beep, "
        "please say your booking details or a question about our menu."
    )
    return record_and_post_to("/twilio/voice/process", prompt_text=prompt, lang="en-GB")

@app.post("/twilio/voice/process")
async def process_audio(RecordingUrl: str = Form(...)):
    """
    Twilio posts RecordingUrl of the user's utterance.
    We fetch the audio, transcribe, detect intent, and reply with either:
      - TTS MP3 (if ElevenLabs configured) streamed back
      - OR TwiML <Say> fallback (Twilio's own TTS)
    """
    # 1) Download the audio file from Twilio (appending .wav is standard in many regions)
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.get(f"{RecordingUrl}.wav")
        r.raise_for_status()
        audio_bytes = r.content

    # 2) Transcribe with Whisper
    text = await transcribe_wav(audio_bytes)
    lang = detect_lang(text) if text else "en"
    intent = detect_intent(text) if text else "unknown"

    # 3) Route by intent
    if intent == "reservation":
        reply = (
            "I can help with a booking. "
            "Please say your name, phone number, number of guests, date and time."
        )
    elif intent == "faq":
        reply = (
            FAQ["hours"].format(hours=settings.opening_hours) + " " +
            FAQ["address"].format(address=settings.restaurant_address)
        )
    else:
        # Fallback to LLM for a short polite response using context
        reply = await gen_reply(text or "Hello", {
            "hours": settings.opening_hours,
            "address": settings.restaurant_address,
            "phone": settings.restaurant_phone,
        })

    # 4) Try ElevenLabs TTS first; if not configured, fallback to Twilio <Say>
    try:
        audio = await synthesize(reply)  # requires ELEVENLABS_* env
        return StreamingResponse(io.BytesIO(audio), media_type="audio/mpeg")
    except Exception:
        # No ElevenLabs or an error? Use Twilio's TTS.
        return say_twiml(reply, lang="en-GB")
    
