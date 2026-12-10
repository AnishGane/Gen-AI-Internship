from functools import lru_cache
from pathlib import Path

from pydantic import AliasChoices, Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

def _find_root() -> Path:
    """Project root = the folder that contains app/main.py (works whatever the folder is named)."""
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "app" / "main.py").exists():
            return parent
    return here.parents[2]

ROOT = _find_root()
ENV_FILES = tuple(dict.fromkeys([ROOT.parent / ".env", Path.cwd() / ".env", ROOT / ".env"]))
DEFAULT_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_EMBEDDING = "sentence-transformers/all-MiniLM-L6-v2"

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILES, extra="ignore",
                                      populate_by_name=True)

    openrouter_api_key: str = ""
    openrouter_model: str = Field(
        "", validation_alias=AliasChoices("OPENROUTER_MODEL", "LLM_MODEL"))
    openrouter_model_alt: str = Field(
        "", validation_alias=AliasChoices("OPENROUTER_MODEL_ALT", "LLM_MODEL_ALT"))
    openrouter_base_url: str = Field(
        DEFAULT_BASE_URL, validation_alias=AliasChoices("OPENROUTER_BASE_URL", "BASE_URL"))
    llm_timeout_seconds: float = Field(
        45.0, validation_alias=AliasChoices("LLM_TIMEOUT_SECONDS", "LLM_TIMEOUT_S"))
    llm_max_tokens: int = 700

    qdrant_url: str = ""
    qdrant_api_key: str = ""
    qdrant_path: str = "./data_store/qdrant"
    collection_name: str = "internship_knowledge"

    embedding_provider: str = "huggingface"
    embedding_model: str = DEFAULT_EMBEDDING

    top_k: int = 4
    min_score: float = Field(
        0.30, validation_alias=AliasChoices("MIN_SCORE", "RELEVANCE_THRESHOLD"))
    chunk_size: int = 800
    chunk_overlap: int = 120

    max_retries: int = 1
    max_upload_mb: int = 10
    history_turns: int = 3

    sqlite_path: str = "./data_store/app.db"
    samples_dir: str = "./data"
    eval_dataset: str = "./evals/dataset.json"
    eval_candidates: str = "./evals/candidates.json"

    @model_validator(mode="after")
    def _fix_values(self):
        self.embedding_provider = (self.embedding_provider or "huggingface").strip().lower()
        if not self.embedding_model.strip():
            self.embedding_model = DEFAULT_EMBEDDING
        # A placeholder such as "openrouter_base_url" is not a URL: use the default.
        if not self.openrouter_base_url.startswith(("http://", "https://")):
            self.openrouter_base_url = DEFAULT_BASE_URL
        # Make relative paths independent of the folder you launch from.
        for name in ("qdrant_path", "sqlite_path", "samples_dir", "eval_dataset",
                     "eval_candidates"):
            value = getattr(self, name)
            if value != ":memory:" and not Path(value).is_absolute():
                setattr(self, name, str((ROOT / value).resolve()))
        return self

    def available_models(self) -> list[str]:
        return [m for m in (self.openrouter_model, self.openrouter_model_alt) if m]


@lru_cache
def get_settings() -> Settings:
    return Settings()