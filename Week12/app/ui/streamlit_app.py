import os
import requests
import streamlit as st

API = os.getenv("APP_API_URL", "http://localhost:8000")
st.set_page_config(page_title="Internship Knowledge Copilot", page_icon="📚", layout="wide")

def api(method: str, path: str, timeout: int = 100, **kw):
    try:
        r = requests.request(method, API + path, timeout=timeout, **kw)
    except requests.RequestException as exc:
         return None, (f"Cannot reach the API at {API}. Start it with "
                      f"`uv run uvicorn app.main:app` ({type(exc).__name__}).")

    if r.status_code >= 400:
        try:
            return None, str(r.json().get("detail", r.text))
        except ValueError:
            return None, r.text
    ctype = r.headers.get("content-type", "")
    return (r.json() if "json" in ctype else r.text), None

def loc(item: dict) -> str:
    return f"p.{item['page']}" if item.get("page") else f"chunk {item.get('chunk_index', item.get('index'))}"

# Session State
if "session_id" not in st.session_state:
    data, _ = api("POST", "/sessions")
    st.session_state.session_id = data["session_id"] if data else None
health, health_err = api("GET", "/health")

# App SIdebar
with st.sidebar:
    st.title("📚 Knowledge Copilot")
    if health_err:
        st.error(health_err)
    elif health["setup"]:
        for msg in health["setup"]:
            st.warning(msg)

    st.subheader("Documents")
    up = st.file_uploader("Upload PDF, Markdown or text", type=["pdf", "md", "markdown", "txt"])
    if up and st.button("Index document", use_container_width=True):
        with st.spinner("Extracting, chunking, embedding, indexing…"):
            res, err = api("POST", "/documents", files={"file": (up.name, up.getvalue())})
        if err:
            st.error(err)
        else:
            st.success(f"{res['name']}: {res['chunks']} chunks ({res['status']})")
    if st.button("Load synthetic sample documents", use_container_width=True):
        with st.spinner("Indexing samples…"):
            _, err = api("POST", "/documents/samples")
        st.error(err) if err else st.success("Samples indexed.")

    docs, _ = api("GET", "/documents")
    if not docs:
        st.caption("No documents indexed yet.")
    for d in docs or []:
        c1, c2 = st.columns([4, 1])
        c1.caption(f"**{d['name']}** · {d['chunks']} chunks")
        if c2.button("✕", key=f"del_{d['id']}", help="Remove this document"):
            api("DELETE", f"/documents/{d['id']}")
            st.rerun()
    if docs and st.button("Reset all documents", use_container_width=True):
        api("POST", "/documents/reset")
        st.rerun()

    st.subheader("Chat sessions")
    if st.button("➕ New chat", use_container_width=True):
        data, _ = api("POST", "/sessions")
        if data:
            st.session_state.session_id = data["session_id"]
            st.rerun()
    sessions, _ = api("GET", "/sessions")
    if sessions:
        ids = [s["id"] for s in sessions]
        labels = {s["id"]: f"{s['title']} ({s['id'][:4]})" for s in sessions}
        cur = st.session_state.session_id
        picked = st.selectbox("Switch session", ids, index=ids.index(cur) if cur in ids else 0,
                              format_func=lambda i: labels[i])
        if picked != cur:
            st.session_state.session_id = picked
            st.rerun()

def render_answer(m: dict, key: str) -> None:
    if m.get("error"):
        st.error(m["error"])
    st.markdown(m["answer"])
    if m["insufficient_evidence"]:
        st.warning("Insufficient evidence in the uploaded documents.")
    else:
        st.caption(f"Confidence: **{m['confidence']}**")
    for c in m["citations"]:
        with st.expander(f"[{c['label']}] {c['source']} · {loc(c)}"):
            st.write(c["excerpt"])
    if m.get("follow_ups"):
        st.caption("Follow-ups: " + " · ".join(m["follow_ups"]))
    st.caption(f"route: {m['route']} · {m['latency_ms']} ms · retries: {m['retries']} · "
               f"validation: {m['validation']} · model: {m['model']}")
    st.caption(" → ".join(m["status_trail"]))
    if m["route"] == "document":
        reason = st.text_input("Reason (optional)", key=f"reason_{key}",
                               label_visibility="collapsed", placeholder="Optional reason")
        b1, b2, _ = st.columns([1, 1, 6])
        for col, helpful, label in ((b1, True, "👍 Helpful"), (b2, False, "👎 Not helpful")):
            if col.button(label, key=f"fb_{helpful}_{key}"):
                _, err = api("POST", "/feedback", json={"run_id": m["run_id"], "helpful": helpful,
                                                        "reason": reason or None})
                st.toast(err or "Thanks, feedback saved.")

tab_chat, tab_play, tab_rag, tab_eval, tab_fb = st.tabs(
    ["Chat", "Prompt playground", "RAG inspection", "Evaluation & operations",
     "Feedback review"])

# chat
with tab_chat:
    models = (health or {}).get("models", [])
    with st.expander("Settings"):
        c1, c2, c3 = st.columns(3)
        model = c1.selectbox("Model", models or ["(not configured)"])
        top_k = c2.number_input("Top-k", 1, 20, (health or {}).get("top_k", 4))
        mode = c3.selectbox("Prompt mode", ["zero_shot", "few_shot"])
    msgs, err = api("GET", f"/sessions/{st.session_state.session_id}/messages")
    if err:
        st.error(err)
    if not msgs:
        st.info("Upload a document in the sidebar (or load the samples), then ask a question. "
                "Try one the document answers and one it doesn't.")
    for i, m in enumerate(msgs or []):
        with st.chat_message(m["role"]):
            if m["role"] == "user":
                st.write(m["content"]["text"])
            else:
                render_answer(m["content"], f"{st.session_state.session_id}_{i}")
    q = st.chat_input("Ask about your documents…")
    if q:
        with st.chat_message("user"):
            st.write(q)
        with st.chat_message("assistant"), st.spinner("Searching documents → drafting → checking citations…"):
            res, err = api("POST", "/chat", json={
                "question": q, "session_id": st.session_state.session_id,
                "model": model if models else None, "top_k": int(top_k), "prompt_mode": mode})
        if err:
            st.error(err)
        else:
            st.session_state.last = res
            st.rerun()

# playground
with tab_play:
    st.caption("Same question, same retrieved passages, same system prompt: zero-shot vs few-shot.")
    pq = st.text_input("Question", key="pq")
    if st.button("Compare prompts") and pq:
        with st.spinner("Running both prompts…"):
            res, err = api("POST", "/playground", json={"question": pq,
                                                        "model": (models or [None])[0]})
        if err:
            st.error(err)
        else:
            cols = st.columns(2)
            for col, r in zip(cols, res["results"], strict=True):
                with col:
                    st.subheader(r["mode"].replace("_", "-"))
                    if r["error"]:
                        st.error(r["error"])
                    else:
                        st.write(r["answer"] or "(malformed output)")
                        st.caption(f"citations: {r['citations']} · validation: {r['validation']} "
                                   f"· {r['latency_ms']} ms")
            st.caption("One question is an anecdote, not a benchmark.")

# RAG inspection 
with tab_rag:
    st.caption("Debug view: raw top-k results with similarity scores (separate from normal chat).")
    rq = st.text_input("Search query", key="rq")
    rk = st.slider("Top-k", 1, 20, 4)
    if st.button("Search") and rq:
        hits, err = api("GET", "/retrieval/search", params={"q": rq, "top_k": rk})
        if err:
            st.error(err)
        for h in hits or []:
            flag = "✅ used" if h["above_min_score"] else "⬇ below min score"
            with st.expander(f"{h['score']:.3f} · {h['source']} · {loc(h)} · {flag}"):
                st.write(h["text"])
    last = st.session_state.get("last")
    if last:
        st.subheader("Last chat answer: retrieved passages")
        for h in last["retrieved"]:
            tag = "cited" if h["cited"] else ("sent to model" if h["label"] else "not used")
            with st.expander(f"{h['score']:.3f} · {h['source']} · {loc(h)} · {tag}"):
                st.write(h["text"])

# evaluation & ops
with tab_eval:
    stats, err = api("GET", "/admin/stats")
    if err:
        st.error(err)
    elif stats:
        cols = st.columns(5)
        cols[0].metric("Documents", stats["documents"])
        cols[1].metric("Chunks", stats["chunks"])
        cols[2].metric("Queries", stats["queries"])
        cols[3].metric("Avg latency (ms)", stats["avg_latency_ms"] or "–")
        cols[4].metric("Retries", stats["retries"])
        st.caption(f"Errors: {stats['errors']} · insufficient-evidence answers: "
                   f"{stats['insufficient_answers']} · 👍 {stats['feedback_helpful']} / "
                   f"👎 {stats['feedback_not_helpful']}")

    st.subheader("Run evaluation / model comparison")
    st.caption("Indexes the synthetic samples, runs the fixed question set, and records real "
               "results. Pick two models to compare. Tiny sample: report numbers, not winners.")
    chosen = st.multiselect("Models", models, default=models[:1])
    use_llm = st.checkbox("Use LLM (uncheck for retrieval-only)", value=bool(models))
    if st.button("Run evaluation"):
        with st.spinner("Running… this makes one or more model calls per question."):
            res, err = api("POST", "/evaluation/run", timeout=900,
                           json={"models": chosen or None, "use_llm": use_llm})
        st.error(err) if err else st.success("Done.")
    hist, _ = api("GET", "/evaluation/history")
    if hist:
        rows = [{"date": h["created_at"], "model": h["model"], **h["result"]["summary"]}
                for h in hist]
        st.dataframe(rows, use_container_width=True)
        latest = hist[0]["result"]
        with st.expander("Latest per-question results"):
            st.dataframe(latest["cases"], use_container_width=True)
        report, _ = api("GET", "/evaluation/export")
        if report:
            st.download_button("Download Markdown report", report, "experiment_report.md")

    st.subheader("Run history (traces)")
    runs, _ = api("GET", "/admin/runs")
    if runs:
        st.dataframe(runs, use_container_width=True)
        pick = st.selectbox("Open a run", [r["id"] for r in runs])
        detail, _ = api("GET", f"/admin/runs/{pick}")
        if detail:
            st.json(detail)

# feedback review
with tab_fb:
    st.caption("Unanswered, low-evidence, failed or poorly rated queries.")
    items, err = api("GET", "/feedback/review")
    if err:
        st.error(err)
    for it in items or []:
        c1, c2 = st.columns([6, 2])
        why = ("not helpful" if it["helpful"] == 0 else it["error"] or it["validation"]
               if it["validation"] != "ok" else "insufficient evidence")
        c1.write(f"**{it['question']}**  \n_{why}_ · {it['model']} · {it['reason'] or ''}")
        if c2.button("Save as eval candidate", key=f"cand_{it['run_id']}"):
            _, err = api("POST", f"/feedback/to-eval/{it['run_id']}")
            st.toast(err or "Saved to evals/candidates.json")
    if not items:
        st.info("Nothing to review yet.")
