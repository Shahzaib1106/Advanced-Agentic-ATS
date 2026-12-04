import json
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.database.database import get_db
from backend.app.database.models import (
    AuditLog,
    Job,
    RankingResult,
    RankingRun,
    Resume,
    ResumeSection,
)
from backend.app.schemas.ranking import HumanDecision, RankingRequest
from backend.app.services.ranking import DEFAULT_WEIGHTS, ModelUnavailable, rank_candidates


router = APIRouter(tags=["Rankings"])


@router.post("/api/v1/jobs/{job_id}/rankings", status_code=201)
def create_ranking(job_id: int, payload: RankingRequest, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found.")

    resumes = db.scalars(
        select(Resume).where(Resume.parsing_status == "completed")
    ).all()
    try:
        sections = db.scalars(
            select(ResumeSection).where(
                ResumeSection.resume_id.in_([resume.id for resume in resumes])
            )
        ).all() if resumes else []
        sections_by_resume = {}
        for section in sections:
            sections_by_resume.setdefault(section.resume_id, []).append(section)
        ranked = rank_candidates(
            job,
            resumes,
            payload.weights,
            db=db,
            sections_by_resume=sections_by_resume,
            retrieval_mode=payload.retrieval_mode,
            rerank=payload.rerank,
            rerank_top_k=payload.rerank_top_k,
        )
    except ModelUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    run = RankingRun(job_id=job.id, status="completed")
    db.add(run)
    db.flush()
    response_results = []
    for rank, item in enumerate(ranked, start=1):
        resume = item["resume"]
        for evidence in item["evidence"]:
            evidence["resume_id"] = resume.id
        result = RankingResult(
            ranking_run_id=run.id,
            resume_id=resume.id,
            rank=rank,
            total_score=item["score"],
            score_breakdown=json.dumps({
                "scores": item["breakdown"],
                "weights": item["weights"],
                "retrieval_method": item["retrieval_method"],
            }),
            explanation=item["explanation"],
            evidence=json.dumps(item["evidence"]),
            human_decision="pending",
        )
        db.add(result)
        db.flush()
        response_results.append({
            "result_id": result.id,
            "resume_id": resume.id,
            "candidate_name": resume.candidate_name,
            "rank": rank,
            "score": item["score"],
            "breakdown": item["breakdown"],
            "weights": item["weights"],
            "retrieval_method": item["retrieval_method"],
            "reranker": item["reranker"],
            "explanation": item["explanation"],
            "evidence": item["evidence"],
            "human_decision": "pending",
        })
    run.completed_at = datetime.now(timezone.utc)
    db.add(AuditLog(
        action="ranking_created",
        entity_type="ranking_run",
        entity_id=str(run.id),
        details=json.dumps({"job_id": job.id, "candidate_count": len(ranked)}),
    ))
    db.commit()
    return {
        "run_id": run.id,
        "job_id": job.id,
        "status": run.status,
        "weights": {**DEFAULT_WEIGHTS, **(payload.weights or {})},
        "results": response_results,
    }


@router.get("/api/v1/rankings/{run_id}")
def get_ranking(run_id: int, db: Session = Depends(get_db)):
    run = db.get(RankingRun, run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Ranking run not found.")
    rows = db.execute(
        select(RankingResult, Resume)
        .join(Resume, Resume.id == RankingResult.resume_id)
        .where(RankingResult.ranking_run_id == run_id)
        .order_by(RankingResult.rank)
    ).all()
    return {
        "run_id": run.id,
        "job_id": run.job_id,
        "status": run.status,
        "results": [
            {
                "result_id": result.id,
                "resume_id": resume.id,
                "candidate_name": resume.candidate_name,
                "rank": result.rank,
                "score": result.total_score,
                "breakdown": json.loads(result.score_breakdown),
                "evidence": json.loads(result.evidence),
                "explanation": result.explanation,
                "human_decision": result.human_decision,
            }
            for result, resume in rows
        ],
    }


@router.post("/api/v1/ranking-results/{result_id}/decision")
def record_human_decision(
    result_id: int,
    payload: HumanDecision,
    db: Session = Depends(get_db),
):
    result = db.get(RankingResult, result_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Ranking result not found.")
    result.human_decision = payload.decision
    db.add(AuditLog(
        action="human_decision_recorded",
        entity_type="ranking_result",
        entity_id=str(result.id),
        details=json.dumps({"decision": payload.decision, "comments": payload.comments}),
    ))
    db.commit()
    return {"result_id": result.id, "human_decision": result.human_decision}
