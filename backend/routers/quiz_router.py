# backend/routers/quiz_router.py

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, Dict

from sqlalchemy.ext.asyncio import AsyncSession
from backend.db import get_session

from backend.services.quiz_service import QuizService
from backend.services.attempt_service import AttemptService
from backend.models.attempt import Attempt

router = APIRouter()


# -------------------------------
# REQUEST MODELS
# -------------------------------
class GenerateRequest(BaseModel):
    source: Optional[str] = "full"
    num_questions: Optional[int] = 5


class SubmitRequest(BaseModel):
    user_id: str
    quiz_id: str
    answers: Dict[str, str]


# -------------------------------
# GENERATE QUIZ (DB)
# -------------------------------
@router.post("/generate")
async def generate_quiz(payload: GenerateRequest):
    try:
        return await QuizService.generate_quiz_db(
            source=payload.source,
            num_questions=payload.num_questions
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# -------------------------------
# SUBMIT QUIZ (DB)
# -------------------------------
@router.post("/submit")
async def submit_quiz(
    payload: SubmitRequest,
    session: AsyncSession = Depends(get_session)   # <-- FIXED
):
    try:
        result = await QuizService.submit_quiz_db(
            quiz_id=payload.quiz_id,
            user_answers=payload.answers
        )

        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])

        # Save MCQ attempts in DB
        for q in result["questions"]:
            attempt = Attempt(
                user_id=payload.user_id,
                quiz_id=payload.quiz_id,
                mcq_id=q["id"],
                selected=q["user"],
                correct=(q["user"] == q["correct"]),
                skill_tags=q.get("skill_tags", []),
                difficulty=q.get("difficulty", "medium"),
            )

            # FIXED: pass session
            await AttemptService.save_attempt_db(session, attempt)

        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
