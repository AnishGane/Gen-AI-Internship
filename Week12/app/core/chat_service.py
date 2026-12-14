import logging
import time
import uuid

from Week12.app.core.container import Container
from Week12.app.schemas.models import ChatRequest, ChatResponse

log = logging.getLogger(__name__)

def _history(c: Container, session_id: str) -> list[dict]:
    msgs = c.db.get_messages(session_id, limit=c.settings.history_turns * 2)
    pairs, last_q = [], None
    for m in msgs:
        if m["role"] == "user":
            last_q = m["content"]["text"]
        elif last_q is not None and not m["content"].get("error"):
            pairs.append({"question": last_q, "answer": m["content"]["answer"]})
            last_q = None
    return pairs[-c.settings.history_turns:]

def run_chat(c: Container, req: ChatRequest) -> ChatResponse:
    s = c.settings
    session_id = req.session_id or c.db.create_session()
    question = req.question.strip()
    c.db.ensure_session(session_id, question)
    model = req.model or s.openrouter_model
    top_k = req.top_k or s.top_k

    t0 = time.perf_counter()
    state = c.workflow.run(question=question, session_id=session_id, model=model, top_k=top_k,
                           prompt_mode=req.prompt_mode, history=_history(c, session_id))
    latency = int((time.perf_counter() - t0) * 1000)

    ans = state["answer"]
    run_id = uuid.uuid4().hex[:12]
    resp = ChatResponse(
        run_id=run_id, session_id=session_id, route=state["route"], answer=ans.answer,
        citations=state["citations"], confidence=ans.confidence,
        insufficient_evidence=ans.insufficient_evidence, follow_ups=ans.follow_ups,
        status_trail=state["status"], retries=state["attempt"], latency_ms=latency,
        validation=state["validation"], model=model or "none", error=state.get("error"),
        retrieved=state.get("retrieved", []))

    c.db.add_message(session_id, "user", {"text": question})
    c.db.add_message(session_id, "assistant", resp.model_dump())
    retrieved = state.get("retrieved", [])
    c.db.add_run({
        "id": run_id, "session_id": session_id, "question": question, "route": resp.route,
        "retrieved_count": len(retrieved), "top_score": retrieved[0].score if retrieved else None,
        "retries": resp.retries, "model": resp.model, "prompt_mode": req.prompt_mode,
        "latency_ms": latency, "validation": resp.validation,
        "insufficient": resp.insufficient_evidence, "error": resp.error,
        "retrieved_ids": [r.chunk_id for r in retrieved], "status_trail": resp.status_trail})
    log.info("run=%s route=%s retries=%d latency_ms=%d validation=%s", run_id, resp.route,
             resp.retries, latency, resp.validation)
    return resp