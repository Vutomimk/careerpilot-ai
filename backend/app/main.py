from fastapi import FastAPI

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
