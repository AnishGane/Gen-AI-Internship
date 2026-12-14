"""Wires services together once. Tests override get_container with fakes."""
from functools import lru_cache

from Week12.app.core.db import Database
from Week12.app.core.settings import Settings, get_settings
from Week12.app.ingestion.embeddings import Embedder
from Week12.app.ingestion.service import IngestionService
from Week12.app.retrieval.store import VectorStore
from Week12.app.workflow.graph import Workflow
from Week12.app.workflow.llm import LLMClient

class Container:
    def __init__(self, settings: Settings | None = None, embedder=None, llm=None):
        self.settings = settings or get_settings()
        self.db = Database(self.settings.sqlite_path)
        self.embedder = embedder or Embedder(
            self.settings.embedding_model, self.settings.embedding_provider,
            self.settings.openrouter_api_key, self.settings.openrouter_base_url)
        self.llm = llm or LLMClient(self.settings)
        self.store = VectorStore(self.settings)
        self.ingestion = IngestionService(self.settings, self.db, self.embedder, self.store)
        self.workflow = Workflow(self.settings, self.llm, self.embedder, self.store)


@lru_cache
def get_container() -> Container:
    return Container()
