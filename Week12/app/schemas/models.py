from typing import Literal
from pydantic import BaseModel, Field, field_validator

Confidence = Literal["low", "medium", "high"]
PromptMode = Literal["zero_shot", "few_shot"]

class StructuredAnswer(BaseModel):
    answer: str
    citations: list[str] = Field(default_factory=list)
    confidence: Confidence = "low"
    insufficient_evidence: bool = False
    follow_ups: list[str] = Field(default_factory=list)

    @field_validator("citations", mode="before")
    @classmethod
    def _norm_citations(cls, v):
        if v is None:
            return []
        if not isinstance(v, list):
            raise ValueError("citations must be a list")
        return list(dict.fromkeys(str(x).strip().strip("[]").strip().upper() for x in v))

    @field_validator("confidence", mode="before")
    @classmethod
    def _norm_conf(cls, v):
        return str(v).strip().lower() if v else "low"

    @field_validator("follow_ups", mode="before")
    @classmethod
    def _norm_follow(cls, v):
        if not isinstance(v, list):
            return []
        return [str(x) for x in v][:2]

class RetrievedChunk(BaseModel):
    chunk_id: str
    doc_id: str
    source: str
    page: int | None = None
    index: int
    text: str
    score: float
    label: str | None = None 
    cited: bool = False

class Citation(BaseModel):
    label: str
    chunk_id: str
    source: str
    page: int | None = None
    chunk_index: int
    excerpt: str

class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    session_id: str | None = None
    model: str | None = None
    top_k: int | None = Field(default=None, ge=1, le=20)
    prompt_mode: PromptMode = "zero_shot"

class ChatResponse(BaseModel):
    run_id: str
    session_id: str
    route: str
    answer: str
    citations: list[Citation]
    confidence: Confidence
    insufficient_evidence: bool
    follow_ups: list[str]
    status_trail: list[str]
    retries: int
    latency_ms: int
    validation: str
    model: str
    error: str | None = None
    retrieved: list[RetrievedChunk] = Field(default_factory=list)

class FeedbackRequest(BaseModel):
    run_id: str
    helpful: bool
    reason: str | None = Field(default=None, max_length=300)

class PlaygroundRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    model: str | None = None
    top_k: int | None = Field(default=None, ge=1, le=20)

class EvalRequest(BaseModel):
    models: list[str] | None = None
    use_llm: bool = True