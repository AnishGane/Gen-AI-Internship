import threading

from Week12.app.core.errors import AppError

class Embedder:
    def __init__(self, model_name: str):
        self.model_name = model_name
        self._model = None
        self._lock = threading.Lock()

    def _load(self):
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer

                self._model = SentenceTransformer(self.model_name)
            except Exception as exc:
                raise AppError(
                    f"Embedding model '{self.model_name}' could not be loaded. Check your "
                    "internet connection for the first download or the EMBEDDING_MODEL setting.",
                    503, "embedding_unavailable") from exc
        return self._model

    def embed(self, texts: list[str]) -> list[list[float]]:
        with self._lock:
            model = self._load()
            vectors = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
        return [v.tolist() for v in vectors]
