"""All HTTP endpoints."""
import json
import time
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import PlainTextResponse

from Week12.app.core.chat_service import run_chat
from Week12.app.core.container import Container, get_container
from Week12.app.core.errors import AppError
from Week12.app.evaluation.runner import render_report, run_evaluation
from Week12.app.schemas.models import (
    ChatRequest,
    ChatResponse,
    EvalRequest,
    FeedbackRequest,
    PlaygroundRequest,
)
from Week12.app.workflow.answering import generate_answer, validate_answer

router = APIRouter()
C = Depends(get_container)


@router.get("/health")
def health(c: Container = C):
    s = c.settings
    setup = []
    if not c.llm.configured:
        setup.append("Set OPENROUTER_API_KEY and OPENROUTER_MODEL in .env (see .env.example).")
    try:
        chunks = c.store.count()
        qdrant_ok = True
    except AppError as exc:
        chunks, qdrant_ok = 0, False
        setup.append(exc.message)
    return {"status": "ok", "llm_configured": c.llm.configured, "qdrant_ok": qdrant_ok,
            "indexed_chunks": chunks, "models": s.available_models(),
            "embedding_model": s.embedding_model, "top_k": s.top_k, "setup": setup}


@router.post("/documents")
def upload_document(file: UploadFile = File(...), c: Container = C):
    limit = c.settings.max_upload_mb * 1024 * 1024
    data = file.file.read(limit + 1)  # never read more than limit + 1 bytes
    return c.ingestion.ingest(file.filename or "", data)


@router.get("/documents")
def list_documents(c: Container = C):
    return c.db.list_documents()


@router.post("/documents/samples")
def index_samples(c: Container = C):
    return c.ingestion.ingest_samples()


@router.delete("/documents/{doc_id}")
def delete_document(doc_id: str, c: Container = C):
    if not c.ingestion.remove(doc_id):
        raise HTTPException(404, "Document not found.")
    return {"deleted": doc_id}


@router.post("/documents/reset")
def reset_documents(c: Container = C):
    c.ingestion.reset()
    return {"status": "reset"}


@router.get("/retrieval/search")
def retrieval_search(q: str, top_k: int = 4, c: Container = C):
    hits = c.store.search(c.embedder.embed([q])[0], max(1, min(top_k, 20)))
    return [{**h.model_dump(), "above_min_score": h.score >= c.settings.min_score} for h in hits]

@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest, c: Container = C):
    return run_chat(c, req)


@router.post("/sessions")
def new_session(c: Container = C):
    return {"session_id": c.db.create_session()}


@router.get("/sessions")
def sessions(c: Container = C):
    return c.db.list_sessions()


@router.get("/sessions/{session_id}/messages")
def session_messages(session_id: str, c: Container = C):
    return c.db.get_messages(session_id)


@router.post("/feedback")
def feedback(req: FeedbackRequest, c: Container = C):
    if not c.db.add_feedback(req.run_id, req.helpful, req.reason):
        raise HTTPException(404, "Run not found.")
    return {"status": "saved"}


@router.get("/feedback/review")
def feedback_review(c: Container = C):
    return c.db.feedback_review()


@router.post("/feedback/to-eval/{run_id}")
def feedback_to_eval(run_id: str, c: Container = C):
    run = c.db.get_run(run_id)
    if not run:
        raise HTTPException(404, "Run not found.")
    path = Path(c.settings.eval_candidates)
    cases = json.loads(path.read_text()) if path.exists() else []
    cases.append({"id": f"cand-{run_id}", "question": run["question"], "answerable": None,
                  "expected_source": None, "expected_keywords": [],
                  "note": "Review by hand and fill in expectations before using."})
    path.write_text(json.dumps(cases, indent=2))
    return {"saved_to": str(path), "candidates": len(cases)}

@router.post("/playground")
def playground(req: PlaygroundRequest, c: Container = C):
    s = c.settings
    hits = c.store.search(c.embedder.embed([req.question])[0], req.top_k or s.top_k)
    chunks = [h for h in hits if h.score >= s.min_score]
    for i, h in enumerate(chunks):
        h.label = f"S{i + 1}"
    if not chunks:
        raise AppError("No relevant passages found, so there is nothing to compare.", 404,
                       "no_evidence")
    labels = {h.label for h in chunks}
    out = []
    for mode in ("zero_shot", "few_shot"):
        t0 = time.perf_counter()
        row = {"mode": mode, "answer": None, "citations": [], "validation": None, "error": None}
        try:
            res = generate_answer(c.llm, req.question, chunks, [], mode, req.model)
            if res.answer:
                row.update(answer=res.answer.answer, citations=res.answer.citations,
                           confidence=res.answer.confidence,
                           validation=validate_answer(res.answer, labels))
            else:
                row["validation"] = "malformed_output"
        except AppError as exc:
            row["error"] = exc.message
        row["latency_ms"] = int((time.perf_counter() - t0) * 1000)
        out.append(row)
    return {"passages": [h.model_dump() for h in chunks], "results": out}

@router.get("/admin/stats")
def stats(c: Container = C):
    return c.db.stats()


@router.get("/admin/runs")
def runs(limit: int = 50, c: Container = C):
    return c.db.list_runs(limit)


@router.get("/admin/runs/{run_id}")
def run_detail(run_id: str, c: Container = C):
    run = c.db.get_run(run_id)
    if not run:
        raise HTTPException(404, "Run not found.")
    return run

@router.post("/evaluation/run")
def evaluation_run(req: EvalRequest, c: Container = C):
    models = req.models or [c.settings.openrouter_model]
    if not (req.use_llm and c.llm.configured):
        models = [None]
    return [run_evaluation(c, m, req.use_llm) for m in models]


@router.get("/evaluation/history")
def evaluation_history(c: Container = C):
    return c.db.list_evals()


@router.get("/evaluation/export", response_class=PlainTextResponse)
def evaluation_export(c: Container = C):
    evals = c.db.list_evals(1)
    if not evals:
        raise HTTPException(404, "Run an evaluation first.")
    return render_report(evals[0]["result"])
