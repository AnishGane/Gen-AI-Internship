import pytest
from pydantic import ValidationError

from Week12.app.schemas.models import StructuredAnswer
from Week12.app.workflow.answering import parse_answer, validate_answer

def test_parse_handles_code_fences_and_label_formats():
    raw = '```json\n{"answer": "x", "citations": ["[s1]"], "confidence": "HIGH"}\n```'
    a = parse_answer(raw)
    assert a.citations == ["S1"] and a.confidence == "high"

def test_malformed_json_raises():
    with pytest.raises((ValueError, ValidationError)):
        parse_answer("sorry, I cannot do that")

def test_validate_rules():
    ok = StructuredAnswer(answer="a", citations=["S1"])
    assert validate_answer(ok, {"S1"}) == "ok"
    assert validate_answer(StructuredAnswer(answer="a", citations=["S2"]), {"S1"}) == "invalid_citation"
    assert validate_answer(StructuredAnswer(answer="a"), {"S1"}) == "missing_citation"
    assert validate_answer(StructuredAnswer(answer=" ", citations=["S1"]), {"S1"}) == "empty_answer"
    assert validate_answer(StructuredAnswer(answer="idk", insufficient_evidence=True), set()) == "ok"
