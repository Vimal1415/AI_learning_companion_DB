# backend/models/attempt_db.py
import uuid
from sqlalchemy import Column, String, Boolean, Float
from sqlalchemy.dialects.postgresql import ARRAY
from backend.db import Base

class AttemptDB(Base):
    __tablename__ = "attempts"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, nullable=False)
    quiz_id = Column(String, nullable=False)     # FIXED (you were missing this)
    mcq_id = Column(String, nullable=False)
    selected = Column(String, nullable=False)
    correct = Column(Boolean, nullable=False)
    skill_tags = Column(ARRAY(String), default=[])
    difficulty = Column(String, default="medium")
    time_taken = Column(Float, default=0.0)
