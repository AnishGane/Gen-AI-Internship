"""Qdrant access behind a small service class."""
import threading
import uuid

from qdrant_client import QdrantClient, models

from Week12.app.core.errors import AppError
from Week12.app.core.settings import Settings
from Week12.app.ingestion.chunking import Chunk
from Week12.app.schemas.models import RetrievedChunk

_NS = uuid.UUID("6f1c2b7e-0000-4000-8000-000000000001")

class VectorStore:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.collection = settings.collection_name
        self._client: QdrantClient | None = None
        self._lock = threading.RLock()

    @property
    def client(self) -> QdrantClient:
        if self._client is None:
            s = self.settings
            try:
                if s.qdrant_url:
                    self._client = QdrantClient(url=s.qdrant_url, api_key=s.qdrant_api_key or None, timeout=10)
                elif s.qdrant_path == ":memory:":
                    self._client = QdrantClient(":memory:")
                else:
                    self._client = QdrantClient(path=s.qdrant_path)
            except Exception as exc:
                raise AppError("Could not open the Qdrant vector store. Check QDRANT_URL / "
                               "QDRANT_PATH (local mode allows only one running process).",
                               503, "qdrant_unavailable") from exc
        return self._client

    def _foreign_reason(self) -> str | None:
        c = self.client
        if not c.collection_exists(self.collection):
            return None
        vectors = c.get_collection(self.collection).config.params.vectors
        if isinstance(vectors, dict):
            return "it uses named vectors (e.g. dense+sparse), like another project's collection"
        if c.count(self.collection, exact=True).count == 0:
            return None
        points, _ = c.scroll(self.collection, limit=1, with_payload=True)
        payload = points[0].payload or {} if points else {}
        if not {"chunk_id", "doc_id", "source", "text"} <= payload.keys():
            return "its points do not have this app's payload fields"
        return None

    def _refuse_foreign(self) -> None:
        reason = self._foreign_reason()
        if reason:
            raise AppError(
                f"Collection '{self.collection}' was not created by this app ({reason}). "
                "Set a different COLLECTION_NAME in .env so your other data is not touched.",
                409, "foreign_collection")

    def ensure_collection(self, dim: int) -> None:
        with self._lock:
            c = self.client
            if not c.collection_exists(self.collection):
                c.create_collection(
                    self.collection,
                    vectors_config=models.VectorParams(size=dim, distance=models.Distance.COSINE))
                return
            size = c.get_collection(self.collection).config.params.vectors.size
            if size != dim:
                raise AppError(
                    f"Collection '{self.collection}' has dimension {size} but the embedding model "
                    f"produces {dim}. Reset documents or use a different COLLECTION_NAME.",
                    409, "dimension_mismatch")

    def upsert(self, chunks: list[Chunk], vectors: list[list[float]]) -> None:
        points = [
            models.PointStruct(
                id=str(uuid.uuid5(_NS, ch.chunk_id)), vector=vec,
                payload={"chunk_id": ch.chunk_id, "doc_id": ch.doc_id, "source": ch.doc_name,
                         "page": ch.page, "index": ch.index, "text": ch.text})
            for ch, vec in zip(chunks, vectors, strict=True)
        ]
        with self._lock:
            self.client.upsert(self.collection, points=points, wait=True)

    def search(self, vector: list[float], top_k: int) -> list[RetrievedChunk]:
        with self._lock:
            if not self.client.collection_exists(self.collection):
                return []
            res = self.client.query_points(self.collection, query=vector, limit=top_k,
                                           with_payload=True).points
        return [
            RetrievedChunk(chunk_id=p.payload["chunk_id"], doc_id=p.payload["doc_id"],
                           source=p.payload["source"], page=p.payload.get("page"),
                           index=p.payload["index"], text=p.payload["text"], score=float(p.score))
            for p in res
        ]

    def delete_document(self, doc_id: str) -> None:
        with self._lock:
            if self.client.collection_exists(self.collection):
                self.client.delete(
                    self.collection,
                    points_selector=models.FilterSelector(filter=models.Filter(must=[
                        models.FieldCondition(key="doc_id",
                                              match=models.MatchValue(value=doc_id))])))

    def reset(self) -> None:
        with self._lock:
            if self.client.collection_exists(self.collection):
                self.client.delete_collection(self.collection)

    def count(self) -> int:
        with self._lock:
            if not self.client.collection_exists(self.collection):
                return 0
            return self.client.count(self.collection, exact=True).count
    
    def close(self) -> None:
        with self._lock:
            if self._client is not None:
                try:
                    self._client.close()
                except Exception: 
                    pass
                self._client = None
