from fastapi import Header, HTTPException
from .config import settings

# Example Twilio signature validation placeholder (add real validation for prod)
async def verify_twilio(x_twilio_signature: str | None = Header(default=None)):
    if settings.app_env == "prod" and not x_twilio_signature:
        raise HTTPException(status_code=401, detail="Missing Twilio signature")
    return True