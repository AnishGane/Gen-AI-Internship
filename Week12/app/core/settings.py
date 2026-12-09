from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    openrouter_api_key: str = ""
    openrouter_model: str = ""
    openrouter_model_alt: str = ""
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    llm_timeout_seconds: float = 45.0
    llm_max_tokens: int = 700

    qdrant_url: str = ""
    qdrant_path: str = "./data_store/qdrant"
    collection_name: str = "internship_knowledge"

    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    top_k: int = 4
    min_score: float = 0.30
    chunk_size: int = 800
    chunk_overlap: int = 120

    max_retries: int = 1
    max_upload_mb: int = 10
    history_turns: int = 3

    sqlite_path: str = "./data_store/app.db"
    samples_dir: str = "./data"
    eval_dataset: str = "./evals/dataset.json"
    eval_candidates: str = "./evals/candidates.json"

    def available_models(self) -> list[str]:
        return [m for m in (self.openrouter_model, self.openrouter_model_alt) if m]

@lru_cache
def get_settings() -> Settings:
    return Settings()