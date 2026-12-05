import json
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.agents.workflow import (
    WorkflowContext,
    WorkflowError,
    execute_ranking_workflow,
)
from backend.app.database.database import get_db
from backend.app.database.models import (
    AuditLog,
    AgentTrace,
    Job,
    RankingResult,
    RankingRun,
    Resume,
    ResumeSection,
)
from backend.app.schemas.ranking import HumanDecision, RankingRequest
from backend.app.services.ranking import DEFAULT_WEIGHTS, ModelUnavailable
from backend.app.security import get_current_user


router = APIRouter(tags=["Rankings"])


@router.post("/api/v1/jobs/{job_id}/rankings", status_code=201)
def create_ranking(
    job_id: int,
    payload: RankingRequest,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    job = db.get(Job, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found.")

    resumes = db.scalars(
        select(Resume).where(Resume.parsing_status == "completed")
    ).all()
    run = RankingRun(job_id=job.id, status="running")
    db.add(run)
    db.flush()
    try:
        sections = db.scalars(
            select(ResumeSection).where(
                ResumeSection.resume_id.in_([resume.id for resume in resumes])
            )
        ).all() if resumes else []
        sections_by_resume = {}
        for section in sections:
            sections_by_resume.setdefault(section.resume_id, []).append(section)
        ranked = execute_ranking_workflow(WorkflowContext(
            job=job,
            resumes=resumes,
            db=db,
            ranking_run_id=run.id,
            sections_by_resume=sections_by_resume,
            weights=payload.weights,
            retrieval_mode=payload.retrieval_mode,
            rerank=payload.rerank,
            rerank_top_k=payload.rerank_top_k,
        ))
    except ModelUnavailable as exc:
        run.status = "failed"
        run.completed_at = datetime.now(timezone.utc)
        db.commit()
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except (ValueError, WorkflowError) as exc:
        run.status = "failed"
        run.completed_at = datetime.now(timezone.utc)
        db.commit()
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        run.status = "failed"
        run.completed_at = datetime.now(timezone.utc)
        db.commit()
        raise HTTPException(
            status_code=500,
            detail="Ranking workflow failed; inspect the run traces.",
        ) from exc

    run.status = "completed"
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
                "matched_required_skills": item["matched_required_skills"],
                "missing_required_skills": item["missing_required_skills"],
                "pipeline_version": item["pipeline_version"],
                "model_versions": item["model_versions"],
                "retrieval_rank": item["retrieval_rank"],
                "rrf_score": item["rrf_score"],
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
            "matched_required_skills": item["matched_required_skills"],
            "missing_required_skills": item["missing_required_skills"],
            "pipeline_version": item["pipeline_version"],
            "model_versions": item["model_versions"],
            "retrieval_rank": item["retrieval_rank"],
            "rrf_score": item["rrf_score"],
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
        actor_id=user.id,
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
def get_ranking(run_id: int, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    run = db.get(RankingRun, run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Ranking run not found.")
    rows = db.execute(
        select(RankingResult, Resume)
        .join(Resume, Resume.id == RankingResult.resume_id)
        .where(RankingResult.ranking_run_id == run_id)
        .order_by(RankingResult.rank)
    ).all()
    traces = db.scalars(
        select(AgentTrace)
        .where(AgentTrace.ranking_run_id == run_id)
        .order_by(AgentTrace.id)
    ).all()
    return {
        "run_id": run.id,
        "job_id": run.job_id,
        "status": run.status,
        "traces": [
            {
                "agent": trace.agent_name,
                "state": trace.state,
                "status": trace.status,
                "input_summary": json.loads(trace.input_summary or "{}"),
                "output_summary": json.loads(trace.output_summary or "{}"),
                "duration_ms": trace.duration_ms,
            }
            for trace in traces
        ],
        "results": [
            {
                "result_id": result.id,
                "resume_id": resume.id,
                "candidate_name": resume.candidate_name,
                "rank": result.rank,
                "score": result.total_score,
                "breakdown": json.loads(result.score_breakdown),
                "matched_required_skills": json.loads(result.score_breakdown).get("matched_required_skills", []),
                "missing_required_skills": json.loads(result.score_breakdown).get("missing_required_skills", []),
                "pipeline_version": json.loads(result.score_breakdown).get("pipeline_version"),
                "model_versions": json.loads(result.score_breakdown).get("model_versions", {}),
                "retrieval_rank": json.loads(result.score_breakdown).get("retrieval_rank"),
                "rrf_score": json.loads(result.score_breakdown).get("rrf_score"),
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
    user=Depends(get_current_user),
):
    result = db.get(RankingResult, result_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Ranking result not found.")
    result.human_decision = payload.decision
    from backend.app.database.models import Approval
    db.add(Approval(
        ranking_result_id=result.id,
        reviewer_id=user.id,
        decision=payload.decision,
        comments=payload.comments,
    ))
    db.add(AuditLog(
        action="human_decision_recorded",
        entity_type="ranking_result",
        entity_id=str(result.id),
        actor_id=user.id,
        details=json.dumps({"decision": payload.decision, "comments": payload.comments}),
    ))
    db.commit()
    return {"result_id": result.id, "human_decision": result.human_decision}
