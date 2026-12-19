import re
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.cv_document import CVDocument
from app.models.job import Job
from app.models.user import User
from app.services.ai_prompts import (
    build_career_coach_prompt,
    build_cv_improvement_prompt,
    build_interview_prep_prompt,
)
from app.services.ai_response import parse_ai_json_response
from app.services.career_evidence import build_career_evidence
from app.services.cv_feedback import sanitize_cv_feedback
from app.services.ollama_client import OllamaClient, OllamaError

router = APIRouter(prefix="/api/v1/ai", tags=["Local AI"])


class CareerCoachRequest(BaseModel):
    cv_id: UUID


class CVImprovementRequest(BaseModel):
    cv_id: UUID


class InterviewPreparationRequest(BaseModel):
    job_id: UUID


@router.get("/status")
async def ai_status():
    client = OllamaClient()

    try:
        models = await client.list_models()
        return {
            "available": True,
            "configured_model": client.model,
            "configured_model_available": client.model in models,
            "models": models,
        }
    except OllamaError:
        return {
            "available": False,
            "configured_model": client.model,
            "configured_model_available": False,
            "models": [],
            "message": "Ollama is currently unavailable.",
        }


@router.post("/test")
async def test_ai_connection(
    current_user: User = Depends(get_current_user),
):
    client = OllamaClient()

    try:
        result = await client.chat(
            [
                {
                    "role": "user",
                    "content": "Say only: CareerPilot AI is connected.",
                }
            ],
            options={
                "temperature": 0,
                "num_predict": 30,
            },
        )

        return {
            "success": True,
            "model": result["model"],
            "response": result["response"],
        }

    except OllamaError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc


@router.post("/cv-improvements")
async def generate_cv_improvements(
    data: CVImprovementRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    cv = (
        db.query(CVDocument)
        .filter(
            CVDocument.id == data.cv_id,
            CVDocument.user_id == current_user.id,
        )
        .first()
    )

    if cv is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="CV not found.",
        )

    client = OllamaClient()

    try:
        result = await client.chat(
            build_cv_improvement_prompt(cv.extracted_text),
            response_format="json",
            options={
                "temperature": 0.2,
                "num_predict": 1200,
            },
        )

        analysis = parse_ai_json_response(
            result["response"],
            [
                "strengths",
                "weaknesses",
                "improvement_suggestions",
            ],
        )
        analysis = sanitize_cv_feedback(analysis, cv.extracted_text)

        return {
            "success": True,
            "cv_id": str(cv.id),
            "model": result["model"],
            "analysis": analysis,
        }

    except OllamaError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc


@router.post("/interview-prep")
async def generate_interview_preparation(
    data: InterviewPreparationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    job = (
        db.query(Job)
        .filter(
            Job.id == data.job_id,
            Job.user_id == current_user.id,
        )
        .first()
    )

    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found.",
        )

    job_context = (
        f"Job title: {job.title}\n"
        f"Company: {job.company}\n"
        f"Location: {job.location or 'Not specified'}\n"
        f"Employment type: {job.employment_type or 'Not specified'}\n"
        f"Job description: {job.description}\n"
        f"Required skills: {', '.join(job.required_skills or [])}\n"
        f"Qualification requirements: "
        f"{job.qualification_requirements or 'Not specified'}\n"
        f"Experience requirements: "
        f"{job.experience_requirements or 'Not specified'}"
    )

    client = OllamaClient()

    try:
        result = await client.chat(
            build_interview_prep_prompt(job_context),
            response_format="json",
            options={
                "temperature": 0.3,
                "num_predict": 1500,
            },
        )

        preparation = parse_ai_json_response(
            result["response"],
            [
                "technical_questions",
                "general_questions",
                "preparation_tips",
            ],
        )

        return {
            "success": True,
            "job_id": str(job.id),
            "job_title": job.title,
            "company": job.company,
            "model": result["model"],
            "preparation": preparation,
        }

    except OllamaError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc


def remove_cv_contact_details(cv_text: str) -> str:
    """Remove personal contact details before sending CV text to Ollama."""
    text = re.sub(
        r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}",
        "[email removed]",
        cv_text,
    )
    text = re.sub(
        r"https?://\S+|www\.\S+",
        "[URL removed]",
        text,
        flags=re.IGNORECASE,
    )
    text = re.sub(
        r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)",
        "[phone number removed]",
        text,
    )
    return text


@router.post("/career-coach")
async def generate_career_coaching(
    data: CareerCoachRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    cv = (
        db.query(CVDocument)
        .filter(
            CVDocument.id == data.cv_id,
            CVDocument.user_id == current_user.id,
        )
        .first()
    )

    if cv is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="CV not found.",
        )

    safe_cv_text = remove_cv_contact_details(cv.extracted_text)
    evidence = build_career_evidence(safe_cv_text)
    evidence_context = "\n".join(
        f"{heading}: "
        + ("; ".join(items) if items else "No clear evidence found in this CV.")
        for heading, items in [
            ("Demonstrated skills", evidence["demonstrated_skills"]),
            ("Explicit completed achievements", evidence["completed_achievements"]),
            ("Responsibilities and duties", evidence["responsibilities"]),
            ("Team contributions", evidence["contributions"]),
            ("Explicit skills or training in progress", evidence["skills_in_progress"]),
            ("Capabilities not evidenced in this CV", evidence["not_evidenced_in_cv"]),
        ]
    )
    client = OllamaClient()

    try:
        result = await client.chat(
            build_career_coach_prompt(safe_cv_text, evidence_context),
            response_format="json",
            options={
                "temperature": 0.2,
                "num_predict": 1800,
            },
        )

        coaching = parse_ai_json_response(
            result["response"],
            [
                "career_summary",
                "career_paths",
                "strengths",
                "skills_to_develop",
                "development_plan",
                "recommended_roles",
                "next_steps",
            ],
            object_fields={
                "career_summary",
                "career_paths",
                "strengths",
                "skills_to_develop",
                "development_plan",
                "recommended_roles",
                "next_steps",
            },
        )

        return {
            "success": True,
            "cv_id": str(cv.id),
            "cv_filename": cv.original_filename,
            "model": result["model"],
            "evidence": evidence,
            "coaching": coaching,
        }

    except OllamaError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
