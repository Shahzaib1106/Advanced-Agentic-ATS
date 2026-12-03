
from fastapi import FastAPI

app = FastAPI(
    title="Advanced Agentic ATS",
    description="Evidence-based Agentic Applicant Tracking System",
    version="1.0.0",
)


@app.get("/")
def root():
    return {
        "project": "Advanced Agentic ATS",
        "status": "running",
        "version": "1.0.0",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "database": "pending_initialization",
    }


@app.get("/api/v1/models")
def get_models():
    return {
        "models": []
    }
