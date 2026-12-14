import logging
import re
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from Week12.app.core.errors import AppError
from Week12.app.core.settings import Settings
from Week12.app.ingestion.embeddings import Embedder
from Week12.app.retrieval.store import VectorStore
from Week12.app.schemas.models import Citation, RetrievedChunk, StructuredAnswer
from Week12.app.workflow.answering import generate_answer, validate_answer
from Week12.app.workflow.llm import LLMClient
from Week12.app.workflow.prompts import INSUFFICIENT_TEXT, REWRITE_PROMPT
from Week12.app.workflow.routing import classify_question

log = logging.getLogger(__name__)

STOPWORDS = {"what", "which", "who", "when", "where", "why", "how", "is", "are", "was", "were",
             "the", "a", "an", "of", "to", "in", "on", "for", "and", "or", "do", "does", "did",
             "i", "me", "my", "we", "our", "about", "tell", "please", "can", "you"}

class CopilotState(TypedDict, total=False):
    question: str
    session_id: str
    model: str
    top_k: int
    prompt_mode: str
    history: list[dict]
    route: str
    query: str
    retrieved: list[RetrievedChunk]  
    chunks: list[RetrievedChunk] 
    answer: StructuredAnswer | None
    citations: list[Citation]
    validation: str
    attempt: int
    status: list[str]
    error: str | None
    llm_calls: int

def keyword_query(question: str) -> str:
    words = [w for w in re.findall(r"\w+", question.lower()) if w not in STOPWORDS]
    return " ".join(words) or question

class Workflow:
    def __init__(self, settings: Settings, llm: LLMClient, embedder: Embedder,
                 store: VectorStore):
        self.s, self.llm, self.embedder, self.store = settings, llm, embedder, store
        self.graph = self._build()

    def _build(self):
        g = StateGraph(CopilotState)
        g.add_node("route_step", self.route_step)
        g.add_node("retrieve_step", self.retrieve_step)
        g.add_node("answer_step", self.answer_step)
        g.add_node("validate_step", self.validate_step)
        g.add_node("retry_step", self.retry_step)
        g.add_node("respond_step", self.respond_step)
        g.add_edge(START, "route_step")
        g.add_conditional_edges("route_step", self.after_route)
        g.add_conditional_edges("retrieve_step", self.after_retrieve)
        g.add_edge("answer_step", "validate_step")
        g.add_conditional_edges("validate_step", self.after_validate)
        g.add_edge("retry_step", "retrieve_step")
        g.add_edge("respond_step", END)
        return g.compile()

    def run(self, *, question: str, session_id: str, model: str | None, top_k: int,
            prompt_mode: str, history: list[dict]) -> dict:
        return self.graph.invoke({
            "question": question, "session_id": session_id, "model": model or "",
            "top_k": top_k, "prompt_mode": prompt_mode, "history": history,
            "attempt": 0, "status": [], "llm_calls": 0, "error": None, "validation": "pending",
            "retrieved": [], "chunks": [], "answer": None, "citations": []})

    @staticmethod
    def _st(state: CopilotState, msg: str) -> list[str]:
        return [*state.get("status", []), msg]

    # nodes
    def route_step(self, state: CopilotState) -> dict:
        route, message = classify_question(state["question"])
        out: dict = {"route": route, "status": self._st(state, "Routing question")}
        if route != "document":
            out["answer"] = StructuredAnswer(
                answer=message or "", confidence="high",
                insufficient_evidence=(route == "unsupported"))
            out["validation"] = "ok"
        return out

    def retrieve_step(self, state: CopilotState) -> dict:
        query = state.get("query") or state["question"]
        try:
            vector = self.embedder.embed([query])[0]
            hits = self.store.search(vector, state["top_k"])
        except AppError as exc:
            return {"error": exc.message, "retrieved": [], "chunks": [],
                    "status": self._st(state, "Search failed")}
        usable = [h for h in hits if h.score >= self.s.min_score]
        for i, h in enumerate(usable):
            h.label = f"S{i + 1}"
        return {"retrieved": hits, "chunks": usable, "query": query,
                "status": self._st(state, f"Searching documents ({len(usable)} relevant passages)")}

    def answer_step(self, state: CopilotState) -> dict:
        chunks = state["chunks"]
        if not chunks:
            return {"answer": StructuredAnswer(answer=INSUFFICIENT_TEXT,
                                               insufficient_evidence=True),
                    "status": self._st(state, "No relevant passages found")}
        try:
            outcome = generate_answer(self.llm, state["question"], chunks, state.get("history", []),
                                      state["prompt_mode"], state.get("model") or None)
        except AppError as exc:
            return {"error": exc.message, "answer": None,
                    "status": self._st(state, "Model unavailable")}
        return {"answer": outcome.answer, "llm_calls": state["llm_calls"] + outcome.llm_calls,
                "status": self._st(state, "Drafting answer")}

    def validate_step(self, state: CopilotState) -> dict:
        if state.get("error"):
            return {"validation": "provider_error"}
        answer = state.get("answer")
        labels = {c.label for c in state["chunks"] if c.label}
        result = "malformed_output" if answer is None else validate_answer(answer, labels)
        return {"validation": result,
                "status": self._st(state, "Checking citations" if result == "ok"
                                   else f"Validation failed ({result})")}

    def retry_step(self, state: CopilotState) -> dict:
        query = keyword_query(state["question"])
        calls = state["llm_calls"]
        if self.llm.configured:
            try:
                rewritten = self.llm.complete(
                    [{"role": "system", "content": REWRITE_PROMPT},
                     {"role": "user", "content": state["question"]}],
                    model=state.get("model") or None, max_tokens=60).strip().strip('"')
                calls += 1
                # accept only a plain short one-line query; otherwise keep keyword fallback
                if rewritten and "\n" not in rewritten and "{" not in rewritten \
                        and len(rewritten) <= 200:
                    query = rewritten
            except AppError:
                pass  # fall back to the deterministic keyword query
        return {"attempt": state["attempt"] + 1, "query": query, "answer": None,
                "llm_calls": calls, "status": self._st(state, "Reformulating query and retrying")}

    def respond_step(self, state: CopilotState) -> dict:
        error = state.get("error")
        answer = state.get("answer")
        if error:
            answer = StructuredAnswer(
                answer=f"I couldn't complete this request: {error} Your chat is saved.",
                insufficient_evidence=True)
        elif answer is None or state.get("validation") != "ok":
            answer = StructuredAnswer(
                answer="I could not produce a verified, cited answer from the documents.",
                insufficient_evidence=True)
        by_label = {c.label: c for c in state.get("chunks", []) if c.label}
        citations = []
        for label in answer.citations:
            c = by_label.get(label)
            if c:
                c.cited = True
                citations.append(Citation(label=label, chunk_id=c.chunk_id, source=c.source,
                                          page=c.page, chunk_index=c.index,
                                          excerpt=c.text[:400]))
        return {"answer": answer, "citations": citations,
                "status": self._st(state, "Responding")}

    # edges
    def after_route(self, state: CopilotState) -> str:
        return "retrieve_step" if state["route"] == "document" else "respond_step"

    def after_retrieve(self, state: CopilotState) -> str:
        if state.get("error"):
            return "respond_step"
        if not state["chunks"] and state["attempt"] < self.s.max_retries:
            return "retry_step"
        return "answer_step"

    def after_validate(self, state: CopilotState) -> str:
        if state.get("error"):
            return "respond_step"
        if state["validation"] != "ok" and state["attempt"] < self.s.max_retries:
            return "retry_step"
        return "respond_step"