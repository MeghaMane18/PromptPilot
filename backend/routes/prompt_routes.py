
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.services.classifier import classify_task
from backend.services.clarifier import analyze_requirements
from backend.services.generator import generate_prompt
from backend.services.evaluator import evaluate_prompt
from backend.services.refiner import refine_prompt

from backend.database.db import (
    save_prompt,
    get_prompt_history,
    save_feedback
)


router = APIRouter()


# ==========================================
# REQUEST MODELS
# ==========================================

class GenerateRequest(BaseModel):

    user_description: str = Field(min_length=5)

    target_tool: str = "ChatGPT"

    prompt_mode: str = "Smart Optimization"


class FeedbackRequest(BaseModel):

    prompt_id: int

    rating: int = Field(ge=1, le=5)

    feedback: str | None = None


# ==========================================
# GENERATE PROMPT API
# ==========================================

@router.post("/generate")
def generate(request: GenerateRequest):

    try:

        # 1. Classify user's task
        classification = classify_task(
            request.user_description
        )

        category = classification["category"]

        # 2. Analyze requirements
        clarification = analyze_requirements(
            request.user_description,
            category
        )

        if not clarification["is_sufficient"]:

            return {
                "status": "needs_clarification",
                "category": category,
                "questions": clarification["questions"]
            }

        # 3. Generate optimized prompt using selected mode
        generated = generate_prompt(
            user_description=request.user_description,
            category=category,
            target_tool=request.target_tool,
            prompt_mode=request.prompt_mode
        )

        # 4. Evaluate generated prompt
        evaluation = evaluate_prompt(generated)

        # 5. Refine generated prompt
        refined = refine_prompt(
            generated,
            evaluation
        )

        refined_prompt = refined["refined_prompt"]

        # 6. Save everything in SQLite
        prompt_id = save_prompt(
            original_prompt=request.user_description,
            generated_prompt=generated,
            refined_prompt=refined_prompt,
            category=category,
            target_tool=request.target_tool,
            evaluation_score=evaluation["overall_score"]
        )

        # 7. Return complete response
        return {
            "status": "success",
            "prompt_id": prompt_id,
            "category": category,
            "target_tool": request.target_tool,
            "prompt_mode": request.prompt_mode,
            "generated_prompt": generated,
            "evaluation": evaluation,
            "refined_prompt": refined_prompt,
            "improvements": refined["improvements"]
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# ==========================================
# PROMPT HISTORY API
# ==========================================

@router.get("/history")
def prompt_history():

    try:

        history = get_prompt_history()

        return {
            "status": "success",
            "total": len(history),
            "history": [
                dict(item) for item in history
            ]
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# ==========================================
# FEEDBACK API
# ==========================================

@router.post("/feedback")
def submit_feedback(request: FeedbackRequest):

    try:

        feedback_id = save_feedback(
            prompt_id=request.prompt_id,
            rating=request.rating,
            feedback=request.feedback
        )

        return {
            "status": "success",
            "feedback_id": feedback_id,
            "message": "Feedback saved successfully!"
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
