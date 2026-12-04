
from contextlib import asynccontextmanager

from fastapi import FastAPI

from backend.app.api.resumes import router as resumes_router
from backend.app.api.jobs import router as jobs_router
from backend.app.api.models import router as models_router
from backend.app.api.rankings import router as rankings_router
from backend.app.api.auth import router as auth_router
from backend.app.api.audit import router as audit_router
from backend.app.database.init_db import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Advanced Agentic ATS",
    description="Evidence-based Agentic Applicant Tracking System",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(resumes_router)
app.include_router(jobs_router)
app.include_router(models_router)
app.include_router(rankings_router)
app.include_router(auth_router)
app.include_router(audit_router)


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
        "database": "initialized",
    }
