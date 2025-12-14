# backend/models/mcq_model.py
from sqlalchemy import Column, String, ARRAY
from sqlalchemy.dialects.postgresql import ARRAY as PG_ARRAY
from backend.db import Base
import uuid

class MCQDB(Base):
    __tablename__ = "mcqs"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    question = Column(String, nullable=False)
    options = Column(PG_ARRAY(String), nullable=False)
    correct = Column(String, nullable=False)
    skill_tags = Column(PG_ARRAY(String), default=[])
    difficulty = Column(String, default="medium")
    chunk_indices = Column(PG_ARRAY(String), default=[])
    pdf_id = Column(String, nullable=True)
