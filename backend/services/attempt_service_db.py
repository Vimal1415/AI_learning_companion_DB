# backend/services/attempt_service_db.py
import uuid
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.models.attempt_db import AttemptDB
from backend.models.attempt import Attempt

class AttemptServiceDB:

    @staticmethod
    async def save_attempt(attempt: Attempt, session: AsyncSession):
        attempt_db = AttemptDB(
            id=str(uuid.uuid4()),
            user_id=attempt.user_id,
            mcq_id=attempt.mcq_id,
            selected=attempt.selected,
            correct=attempt.correct,
            skill_tags=attempt.skill_tags,
            difficulty=attempt.difficulty,
            time_taken=attempt.time_taken
        )
        session.add(attempt_db)
        await session.commit()
        await session.refresh(attempt_db)
        return attempt_db

    @staticmethod
    async def get_attempts_by_user(user_id: str, session: AsyncSession):
        result = await session.execute(select(AttemptDB).where(AttemptDB.user_id == user_id))
        return result.scalars().all()

    @staticmethod
    async def get_all_attempts(session: AsyncSession):
        result = await session.execute(select(AttemptDB))
        return result.scalars().all()
