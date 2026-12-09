import json
import time
from datetime import datetime, timezone
from pathlib import Path

from Week12.app.core.container import Container

def load_dataset(path: str) -> list[dict]:
    return json.loads(Path(path).read_text(encoding="utf-8"))

def _keywords_ok(answer: str, keywords: list[str]) -> bool:
    low = answer.lower()
    return all(k.lower() in low for k in keywords)

def run_evaluation(c: Container, model: str | None, use_llm: bool = True) -> dict:
    s = c.settings
    c.ingestion.ingest_samples()
    cases = load_dataset(s.eval_dataset)
    llm_on = use_llm and c.llm.configured
    results = []
    for case in cases:
        t0 = time.perf_counter()
        row = {"id": case["id"], "question": case["question"], "answerable": case["answerable"],
               "hit": None, "citation_valid": None, "answer_ok": None, "retries": 0,
               "error": None}
        try:
            if llm_on:
                st = c.workflow.run(question=case["question"], session_id="eval", model=model,
                                    top_k=s.top_k, prompt_mode="zero_shot", history=[])
                retrieved, ans = st["retrieved"], st["answer"]
                row["retries"] = st["attempt"]
                row["error"] = st.get("error")
                if not row["error"]:
                    row["citation_valid"] = st["validation"] == "ok"
                    if case["answerable"]:
                        row["answer_ok"] = (not ans.insufficient_evidence
                                            and _keywords_ok(ans.answer, case["expected_keywords"]))
                    else:
                        row["answer_ok"] = ans.insufficient_evidence
            else:
                hits = c.store.search(c.embedder.embed([case["question"]])[0], s.top_k)
                retrieved = [h for h in hits if h.score >= s.min_score]
            if case["answerable"]:
                row["hit"] = case["expected_source"] in {h.source for h in retrieved}
        except Exception as exc:  # keep the run going; record a safe category only
            row["error"] = f"{type(exc).__name__}"
        row["latency_ms"] = int((time.perf_counter() - t0) * 1000)
        results.append(row)

    def rate(key, rows):
        vals = [r[key] for r in rows if r[key] is not None]
        return round(sum(vals) / len(vals), 3) if vals else None

    answerable = [r for r in results if r["answerable"]]
    summary = {
        "cases": len(results), "answerable": len(answerable),
        "unanswerable": len(results) - len(answerable),
        f"retrieval_hit_rate_at_{s.top_k}": rate("hit", answerable),
        "citation_validity": rate("citation_valid", results),
        "answer_success": rate("answer_ok", results),
        "avg_latency_ms": round(sum(r["latency_ms"] for r in results) / max(1, len(results))),
        "total_retries": sum(r["retries"] for r in results),
        "error_rate": round(sum(1 for r in results if r["error"]) / max(1, len(results)), 3),
    }
    result = {
        "date": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "mode": "full" if llm_on else "retrieval-only (no LLM configured or use_llm=false)",
        "config": {"model": model if llm_on else None, "embedding_model": s.embedding_model,
                   "chunk_size": s.chunk_size, "chunk_overlap": s.chunk_overlap,
                   "top_k": s.top_k, "min_score": s.min_score, "max_retries": s.max_retries},
        "summary": summary, "cases": results,
        "note": "Demo evaluation on a tiny hand-written set; answer success uses keyword "
                "matching, not human judgement.",
    }
    result["id"] = c.db.save_eval(model if llm_on else None, result)
    return result

def render_report(result: dict) -> str:
    lines = [f"# Experiment report ({result['date']})", "", f"Mode: {result['mode']}", "",
             "## Configuration", ""]
    lines += [f"- {k}: {v}" for k, v in result["config"].items()]
    lines += ["", "## Summary", ""]
    lines += [f"- {k}: {v}" for k, v in result["summary"].items()]
    lines += ["", "## Cases", "", "| id | answerable | hit | citation_valid | answer_ok | "
              "retries | latency_ms | error |", "|---|---|---|---|---|---|---|---|"]
    for r in result["cases"]:
        lines.append(f"| {r['id']} | {r['answerable']} | {r['hit']} | {r['citation_valid']} | "
                     f"{r['answer_ok']} | {r['retries']} | {r['latency_ms']} | {r['error']} |")
    lines += ["", "## Limitations", "", f"- {result['note']}",
              f"- Sample size: {result['summary']['cases']} questions; do not generalise."]
    return "\n".join(lines)
