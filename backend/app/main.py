from fastapi import FastAPI

from app.api.routes.ai import router as ai_router
from app.api.routes.applications import router as applications_router
from app.api.routes.auth import router as auth_router
from app.api.routes.cvs import router as cvs_router
from app.api.routes.jobs import router as jobs_router
from app.api.routes.matches import router as matches_router

app = FastAPI(
    title="CareerPilot AI API",
    description="AI-powered career and job application assistant.",
    version="1.0.0",
)


@app.get("/", tags=["General"])
async def root():
    return {
        "message": "Welcome to CareerPilot AI",
        "application": "CareerPilot AI",
        "version": "1.0.0",
    }


@app.get("/api/v1/health", tags=["Health"])
async def health_check():
    return {
        "status": "healthy",
        "application": "CareerPilot AI API",
    }


app.include_router(auth_router)
app.include_router(cvs_router)
app.include_router(jobs_router)
app.include_router(matches_router)
app.include_router(ai_router)
app.include_router(applications_router)
