# app/models.py
# -----------------------------
# SQLAlchemy ORM models.
# For the PoC we only need a Reservation table.

from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from .db import Base

class Reservation(Base):
    __tablename__ = "reservations"

    # Primary key
    id = Column(Integer, primary_key=True, index=True)

    # Who booked
    name = Column(String(100), nullable=False)
    phone = Column(String(30), nullable=False, index=True)

    # Party size
    guests = Column(Integer, nullable=False)

    # When they want the table
    reservation_time = Column(DateTime(timezone=True), nullable=False)

    # Optional notes (“window seat please”)
    notes = Column(String(255), nullable=True)

    # Audit field
    created_at = Column(DateTime(timezone=True), server_default=func.now())

#TO TEST:
#python - <<'PY'
#from app.db import engine, Base
#from app.models import Reservation
#Base.metadata.create_all(bind=engine)
#print("tables created")
#PY