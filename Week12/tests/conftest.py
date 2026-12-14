import hashlib
import math
import re

import pytest

from Week12.app.core.container import Container
from Week12.app.core.settings import Settings

class FakeEmbedder:
    DIM = 4096

    def embed(self, texts):
        out = []
        for t in texts:
            v = [0.0] * self.DIM
            for w in re.findall(r"\w+", t.lower()):
                v[int(hashlib.md5(w.encode()).hexdigest(), 16) % self.DIM] += 1.0
            n = math.sqrt(sum(x * x for x in v)) or 1.0
            out.append([x / n for x in v])
        return out

class FakeLLM:
    def __init__(self, reply="{}"):
        self.reply = reply
        self.calls = 0
        self.configured = True

    def complete(self, messages, model=None, temperature=0.1, max_tokens=None):
        self.calls += 1
        r = self.reply(messages) if callable(self.reply) else self.reply
        if isinstance(r, Exception):
            raise r
        return r

GOOD = ('{"answer": "Chunk size is 800 with overlap 120.", "citations": ["S1"], '
        '"confidence": "high", "insufficient_evidence": false, "follow_ups": []}')
BAD_CITE = ('{"answer": "Made up.", "citations": ["S9"], "confidence": "high", '
            '"insufficient_evidence": false, "follow_ups": []}')

NOTES = (b"# Notes\n\nThe team chose a chunk size of 800 characters with an overlap of 120 "
         b"characters for splitting documents. Qdrant stores vectors with cosine distance.\n")

@pytest.fixture
def settings(tmp_path):
    return Settings(_env_file=None, qdrant_path=":memory:", sqlite_path=str(tmp_path / "t.db"),
                    min_score=0.1, openrouter_api_key="k", openrouter_model="fake/model",
                    samples_dir=str(tmp_path / "nosamples"))

@pytest.fixture
def make_container(settings):
    def _make(llm):
        return Container(settings=settings, embedder=FakeEmbedder(), llm=llm)
    return _make