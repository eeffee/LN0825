# app/schemas.py
# -----------------------------
# Pydantic schemas define the “shape” of inputs/outputs for FastAPI.

from pydantic import BaseModel, Field
from datetime import datetime

class ReservationCreate(BaseModel):
    # Incoming payload when creating a reservation
    name: str
    phone: str
    guests: int = Field(ge=1, le=20)               # guard against weird values
    reservation_time: datetime                     # ISO 8601 string
    notes: str | None = None

class ReservationOut(ReservationCreate):
    # What we return after creating (includes DB-generated id)
    id: int

    class Config:
        from_attributes = True  # allow ORM -> schema conversion

# TO TEST:
#python - <<'PY'
#from app.schemas import ReservationCreate
#sample = ReservationCreate(name="Efe", phone="+4477", guests=2, reservation_time="2025-09-01T19:00:00+01:00")
#print(sample)
#PY