# backend/services/mcq_service_db.py
import uuid
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.mcq_model import MCQDB
from backend.models.question import MCQ

class MCQServiceDB:

    @staticmethod
    async def save_mcq(mcq: MCQ, session: AsyncSession):
        mcq_id = mcq.id or str(uuid.uuid4())
        mcq_db = MCQDB(
            id=mcq_id,
            question=mcq.question,
            options=mcq.options,
            correct=mcq.correct,
            skill_tags=mcq.skill_tags,
            difficulty=mcq.difficulty,
            chunk_indices=mcq.chunk_indices,
            pdf_id=None
        )
        session.add(mcq_db)
        await session.commit()
        await session.refresh(mcq_db)
        return mcq_db

    @staticmethod
    async def get_mcq_by_id(mcq_id: str, session: AsyncSession):
        result = await session.execute(select(MCQDB).where(MCQDB.id == mcq_id))
        return result.scalars().first()

    @staticmethod
    async def get_mcqs_by_pdf(pdf_id: str, session: AsyncSession):
        result = await session.execute(select(MCQDB).where(MCQDB.pdf_id == pdf_id))
        return result.scalars().all()
