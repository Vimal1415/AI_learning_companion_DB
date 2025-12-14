import uuid
import os
from groq import Groq

from backend.models.question import MCQ
from backend.services.ingest import vector_metadata
from backend.services.quiz_service_utils import parse_mcq_text
from backend.services.skill_tag_service import generate_skill_tags

# DB imports
from backend.db import get_session
from backend.services.mcq_service_db import MCQServiceDB

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


class QuizService:
    """
    In-memory store (used only to track which MCQ IDs belong to a quiz).
    DB stores actual MCQs & attempts.
    """
    active_quizzes = {}         # old system (not used for DB)
    active_quizzes_db = {}      # { quiz_id: [mcq_id1, mcq_id2, ...] }

    # ----------------------------------------------------------
    #                 LLM QUIZ GENERATION
    # ----------------------------------------------------------
    @staticmethod
    def generate_quiz(source: str | None = "full", num_questions: int = 5):
        """Generate MCQs using LLM (NOT saved to DB here)."""

        pdf_id = "default_pdf_id"

        # Select chunks
        if source and source.lower() != "full":
            selected_chunks = [
                meta["text"] for meta in vector_metadata
                if source.lower() in meta.get("tags", [])
                or source.lower() in meta.get("section", "").lower()
                or source.lower() in meta["text"].lower()
            ]
        else:
            selected_chunks = [meta["text"] for meta in vector_metadata]

        if len(selected_chunks) == 0:
            selected_chunks = [meta["text"] for meta in vector_metadata]

        context_text = "\n\n".join(selected_chunks[:10])

        prompt = f"""
You are an expert educator. Generate EXACTLY {num_questions} MCQs.
Format:

Question text
A. option1
B. option2
C. option3
D. option4
Correct Answer: A/B/C/D

Use only this context:
{context_text}
"""

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}]
        )

        llm_text = response.choices[0].message.content
        mcqs = parse_mcq_text(llm_text)

        if len(mcqs) == 0:
            raise Exception("LLM returned no valid MCQs.")

        # Generate skill tags
        for mcq in mcqs:
            mcq.skill_tags = generate_skill_tags(
                question=mcq.question,
                options=mcq.options,
                pdf_context=context_text
            )

        quiz_id = str(uuid.uuid4())

        # For old in-memory system (not used now, but kept for compatibility)
        QuizService.active_quizzes[quiz_id] = {
            "pdf_id": pdf_id,
            "questions": mcqs
        }

        return {
            "quiz_id": quiz_id,
            "pdf_id": pdf_id,
            "mcqs": [mcq.model_dump() for mcq in mcqs]
        }

    # ----------------------------------------------------------
    #       NEW (DB-BACKED) — QUIZ GENERATION + SAVE MCQs
    # ----------------------------------------------------------
    @staticmethod
    async def generate_quiz_db(source: str = "full", num_questions: int = 5):
        """
        1. Generate MCQs using LLM
        2. Save MCQs to DB
        3. Store mapping quiz_id -> mcq_ids
        """

        generated = QuizService.generate_quiz(source, num_questions)
        quiz_id = generated["quiz_id"]
        mcqs = generated["mcqs"]

        saved_ids = []

        async for session in get_session():
            for mcq in mcqs:
                mcq_obj = MCQ(**mcq)
                saved = await MCQServiceDB.save_mcq(mcq_obj, session)
                saved_ids.append(saved.id)

        QuizService.active_quizzes_db[quiz_id] = saved_ids

        return {
            "quiz_id": quiz_id,
            "pdf_id": generated["pdf_id"],
            "mcqs": mcqs
        }

    # ----------------------------------------------------------
    #               NEW (DB-BACKED) — QUIZ SUBMISSION
    # ----------------------------------------------------------
    @staticmethod
    async def submit_quiz_db(quiz_id: str, user_answers: dict):
        """
        Fetch MCQs from DB → evaluate → return results.
        """

        if quiz_id not in QuizService.active_quizzes_db:
            return {"error": "Quiz ID not found"}

        mcq_ids = QuizService.active_quizzes_db[quiz_id]

        # Fetch MCQs from DB
        async for session in get_session():
            mcqs = []
            for mid in mcq_ids:
                m = await MCQServiceDB.get_mcq_by_id(mid, session)
                if m:
                    mcqs.append(m)

        score = 0
        weak_topics = []
        detailed_results = []

        for mcq in mcqs:
            user_ans = user_answers.get(mcq.id)
            correct = mcq.correct

            if user_ans == correct:
                score += 1
            else:
                weak_topics.extend(mcq.skill_tags or [])

            detailed_results.append({
                "id": mcq.id,
                "question": mcq.question,
                "correct": mcq.correct,
                "user": user_ans,
                "skill_tags": mcq.skill_tags,
                "difficulty": mcq.difficulty
            })

        return {
            "quiz_id": quiz_id,
            "pdf_id": "default_pdf_id",
            "score": score,
            "total_questions": len(mcqs),
            "weak_topics": list(set(weak_topics)),
            "questions": detailed_results,
            "improvement_advice": QuizService.generate_advice(weak_topics)
        }

    # ----------------------------------------------------------
    #                 ADVICE GENERATOR
    # ----------------------------------------------------------
    @staticmethod
    def generate_advice(weak_topics):
        if not weak_topics:
            return ["Excellent! You mastered all concepts."]

        flat = []
        for t in weak_topics:
            if isinstance(t, list):
                flat.extend(t)
            else:
                flat.append(t)

        unique = list(set(flat))
        top = unique[:3]

        return [f"Review: {topic}" for topic in top]
