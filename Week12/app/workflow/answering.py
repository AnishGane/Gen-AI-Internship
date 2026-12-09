"""Prompt building, JSON parsing, answer generation (with one repair) and validation."""
import json
import re
from dataclasses import dataclass

from pydantic import ValidationError

from Week12.app.schemas.models import RetrievedChunk, StructuredAnswer
from Week12.app.workflow.llm import LLMClient
from Week12.app.workflow.prompts import FEW_SHOT, REPAIR_PROMPT, SYSTEM_PROMPT

@dataclass
class AnswerOutcome:
    answer: StructuredAnswer | None
    llm_calls: int

def _clean(text: str) -> str:
    """Stop passages from closing our evidence tags."""
    return re.sub(r"</?\s*(passage|evidence)[^>]*>", "[tag removed]", text, flags=re.I)

def format_evidence(chunks: list[RetrievedChunk]) -> str:
    parts = []
    for c in chunks:
        loc = f"p.{c.page}" if c.page else f"chunk {c.index}"
        src = c.source.replace('"', "'")
        parts.append(f'<passage label="{c.label}" source="{src}" location="{loc}">\n'
                     f"{_clean(c.text)}\n</passage>")
    return "<evidence>\n" + "\n".join(parts) + "\n</evidence>"

def build_messages(question: str, chunks: list[RetrievedChunk], history: list[dict],
                   mode: str) -> list[dict]:
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    if mode == "few_shot":
        for user, assistant in FEW_SHOT:
            messages += [{"role": "user", "content": user},
                         {"role": "assistant", "content": assistant}]
    convo = ""
    if history:
        convo = "Earlier in this chat:\n" + "\n".join(
            f"Q: {h['question'][:200]}\nA: {h['answer'][:300]}" for h in history) + "\n\n"
    messages.append({"role": "user",
                     "content": f"{convo}{format_evidence(chunks)}\nQuestion: {question}"})
    return messages

def parse_answer(raw: str) -> StructuredAnswer:
    text = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.M).strip()
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end <= start:
        raise ValueError("no JSON object found")
    return StructuredAnswer.model_validate(json.loads(text[start:end + 1]))

def generate_answer(llm: LLMClient, question: str, chunks: list[RetrievedChunk],
                    history: list[dict], mode: str, model: str | None) -> AnswerOutcome:
    messages = build_messages(question, chunks, history, mode)
    raw = llm.complete(messages, model=model)
    try:
        return AnswerOutcome(parse_answer(raw), 1)
    except (ValueError, ValidationError):
        pass
    repair = messages + [{"role": "assistant", "content": raw[:2000]},
                         {"role": "user", "content": REPAIR_PROMPT}]
    raw2 = llm.complete(repair, model=model)
    try:
        return AnswerOutcome(parse_answer(raw2), 2)
    except (ValueError, ValidationError):
        return AnswerOutcome(None, 2)

def validate_answer(answer: StructuredAnswer, valid_labels: set[str]) -> str:
    if not answer.answer.strip():
        return "empty_answer"
    if any(c not in valid_labels for c in answer.citations):
        return "invalid_citation"
    if not answer.insufficient_evidence and not answer.citations:
        return "missing_citation"
    return "ok"