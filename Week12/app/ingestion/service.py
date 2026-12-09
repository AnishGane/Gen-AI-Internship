"""Upload, validate, extract, chunk, embed, upsert, record."""
import hashlib
import logging
import uuid
from pathlib import Path

from Week12.app.core.db import Database
from Week12.app.core.errors import AppError
from Week12.app.core.settings import Settings
from Week12.app.ingestion.chunking import build_chunks
from Week12.app.ingestion.embeddings import Embedder
from Week12.app.ingestion.loaders import ALLOWED_EXTENSIONS, extract_pages
from Week12.app.retrieval.store import VectorStore

log = logging.getLogger(__name__)

class IngestionService:
    def __init__(self, settings: Settings, db: Database, embedder: Embedder, store: VectorStore):
        self.settings, self.db, self.embedder, self.store = settings, db, embedder, store

    def ingest(self, filename: str, data: bytes) -> dict:
        s = self.settings
        name = Path(filename or "").name
        if not name:
            raise AppError("The upload has no file name.")
        if not data:
            raise AppError("The file is empty.", 400, "empty_file")
        if len(data) > s.max_upload_mb * 1024 * 1024:
            raise AppError(f"File is larger than {s.max_upload_mb} MB.", 413, "too_large")

        sha = hashlib.sha256(data).hexdigest()
        existing = self.db.get_document_by_hash(sha)
        if existing:
            return {**existing, "status": "already_indexed"}

        pages = extract_pages(name, data)
        doc_id = uuid.uuid4().hex[:12]
        chunks = build_chunks(doc_id, name, pages, s.chunk_size, s.chunk_overlap)
        if not chunks:
            raise AppError("No text chunks could be produced from this file.", 400, "no_chunks")
        vectors = self.embedder.embed([c.text for c in chunks])
        self.store.ensure_collection(len(vectors[0]))
        self.store.upsert(chunks, vectors)
        doc = self.db.add_document(doc_id, name, sha, len(chunks), len(pages))
        log.info("indexed doc_id=%s chunks=%d pages=%d", doc_id, len(chunks), len(pages))
        return {**doc, "status": "indexed"}

    def ingest_samples(self) -> list[dict]:
        """Index the synthetic sample files in data/ (skips ones already indexed)."""
        out = []
        for path in sorted(Path(self.settings.samples_dir).glob("*")):
            if path.suffix.lower() in ALLOWED_EXTENSIONS and path.is_file():
                out.append(self.ingest(path.name, path.read_bytes()))
        return out

    def remove(self, doc_id: str) -> bool:
        self.store.delete_document(doc_id)
        return self.db.delete_document(doc_id)

    def reset(self) -> None:
        self.store.reset()
        self.db.clear_documents()
