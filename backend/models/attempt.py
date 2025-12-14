from pydantic import BaseModel
from typing import Dict

class Attempt(BaseModel):
    user_id: str
    quiz_id: str  # <--- 🌟 ADD THIS FIELD! 🌟
    mcq_id: str
    selected: str
    correct: bool
    skill_tags: list
    difficulty: str
    time_taken: float = 0.0