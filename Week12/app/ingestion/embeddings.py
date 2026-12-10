import threading

from Week12.app.core.errors import AppError

BATCH = 64

class Embedder:
    def __init__(self, model_name: str, provider: str = "huggingface", api_key: str = "",
                 base_url: str = "https://openrouter.ai/api/v1", timeout: float = 60.0):
        self.model_name, self.provider = model_name, provider
        self.api_key, self.base_url, self.timeout = api_key, base_url, timeout
        self._model = None
        self._client = None
        self._lock = threading.Lock()

    def _load_local(self):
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

    #  OpenRouter provider
    def _embed_remote(self, texts: list[str]) -> list[list[float]]:
        import openai

        if not self.api_key:
            raise AppError("EMBEDDING_PROVIDER=openrouter needs OPENROUTER_API_KEY in .env.",
                           503, "embedding_unavailable")
        if self._client is None:
            self._client = openai.OpenAI(api_key=self.api_key, base_url=self.base_url,
                                         timeout=self.timeout, max_retries=0)
        out: list[list[float]] = []
        try:
            for i in range(0, len(texts), BATCH):
                resp = self._client.embeddings.create(model=self.model_name,
                                                      input=texts[i:i + BATCH])
                out.extend(d.embedding for d in sorted(resp.data, key=lambda d: d.index))
        except openai.RateLimitError as exc:
            raise AppError("The embedding model is rate limited right now. Try again shortly.",
                           503, "embedding_unavailable") from exc
        except openai.NotFoundError as exc:
            raise AppError(f"Embedding model '{self.model_name}' was not found on OpenRouter. "
                           "Check EMBEDDING_MODEL.", 503, "embedding_unavailable") from exc
        except openai.APIError as exc:
            raise AppError(f"The embedding request failed ({type(exc).__name__}). Check "
                           "OPENROUTER_API_KEY and EMBEDDING_MODEL.", 503,
                           "embedding_unavailable") from exc
        if len(out) != len(texts):
            raise AppError("The embedding provider returned an unexpected result.", 503,
                           "embedding_unavailable")
        return out

    def embed(self, texts: list[str]) -> list[list[float]]:
        with self._lock:
            if self.provider == "openrouter":
                return self._embed_remote(texts)
            model = self._load_local()
            vectors = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
        return [v.tolist() for v in vectors]