# backend/services/attempt_service.py

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import insert
from backend.models.attempt_db import AttemptDB


class AttemptService:

    @staticmethod
    async def save_attempt_db(session: AsyncSession, attempt):
        """
        Save MCQ attempt to PostgreSQL
        """
        stmt = insert(AttemptDB).values(
            user_id=attempt.user_id,
            quiz_id=attempt.quiz_id,
            mcq_id=attempt.mcq_id,
            selected=attempt.selected,
            correct=attempt.correct,
            skill_tags=attempt.skill_tags,
            difficulty=attempt.difficulty,
            time_taken=attempt.time_taken or 0.0
        )

        await session.execute(stmt)
        await session.commit()
