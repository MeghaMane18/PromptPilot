
from fastapi import FastAPI
from backend.routes.prompt_routes import router as prompt_router
from backend.database.db import initialize_database
from backend.database.db import delete_all_prompts

app = FastAPI(
    title="PromptPilot API",
    description="Hybrid AI Prompt Engineer",
    version="1.0.0"
)

# Initialize SQLite database
initialize_database()

# Register API routes
app.include_router(
    prompt_router,
    prefix="/api/prompts",
    tags=["Prompt Management"]
)


@app.get("/")
def home():
    return {
        "message": "Welcome to PromptPilot API!",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }

from fastapi import HTTPException
from backend.database.db import delete_prompt


@app.delete("/api/prompts/{prompt_id}")
def remove_prompt(prompt_id: int):
    """
    Delete a prompt from prompt history.
    """

    try:
        deleted = delete_prompt(prompt_id)

        if not deleted:
            raise HTTPException(
                status_code=404,
                detail="Prompt not found."
            )

        return {
            "status": "success",
            "message": "Prompt deleted successfully."
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
        
@app.delete("/api/prompts/history/all")
def remove_all_prompts():
    try:
        deleted_count = delete_all_prompts()

        return {
            "status": "success",
            "message": "All prompt history deleted successfully.",
            "deleted_count": deleted_count
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
