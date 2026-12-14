"""OpenRouter client (OpenAI-compatible) with bounded timeouts and friendly errors."""
import logging

import openai

from Week12.app.core.errors import LLMUnavailable
from Week12.app.core.settings import Settings

log = logging.getLogger(__name__)

class LLMClient:
    def __init__(self, settings: Settings):
        self.settings = settings
        self._client: openai.OpenAI | None = None

    @property
    def configured(self) -> bool:
        return bool(self.settings.openrouter_api_key and self.settings.openrouter_model)

    def _get(self) -> openai.OpenAI:
        if self._client is None:
            s = self.settings
            self._client = openai.OpenAI(
                api_key=s.openrouter_api_key, base_url=s.openrouter_base_url,
                timeout=s.llm_timeout_seconds, max_retries=0)  # retries are ours, and bounded
        return self._client

    def complete(self, messages: list[dict], model: str | None = None,
                 temperature: float = 0.1, max_tokens: int | None = None) -> str:
        s = self.settings
        if not self.configured:
            raise LLMUnavailable(
                "The language model is not configured. Set OPENROUTER_API_KEY and "
                "OPENROUTER_MODEL in .env, then restart the API.")
        model = model or s.openrouter_model
        try:
            resp = self._get().chat.completions.create(
                model=model, messages=messages, temperature=temperature,
                max_tokens=max_tokens or s.llm_max_tokens)
        except openai.RateLimitError as exc:
            raise LLMUnavailable("The free model is rate limited right now. Wait a minute "
                                 "or pick another model.") from exc
        except openai.APITimeoutError as exc:
            raise LLMUnavailable("The model took too long to respond. Please try again.") from exc
        except openai.AuthenticationError as exc:
            raise LLMUnavailable("The OpenRouter API key was rejected. Check "
                                 "OPENROUTER_API_KEY.") from exc
        except openai.NotFoundError as exc:
            raise LLMUnavailable(f"Model '{model}' is unavailable. Pick another free model in "
                                 ".env.") from exc
        except openai.APIConnectionError as exc:
            raise LLMUnavailable("Could not reach OpenRouter. Check your connection.") from exc
        except openai.APIError as exc:
            log.warning("LLM API error: %s", type(exc).__name__)
            raise LLMUnavailable("The model provider returned an error. Try again shortly.") from exc
        choice = resp.choices[0] if resp.choices else None
        content = choice.message.content if choice else None
        if not content or not content.strip():
            reason = getattr(choice, "finish_reason", None)
            hint = (" It ran out of tokens before answering: raise LLM_MAX_TOKENS."
                    if reason == "length" else "")
            raise LLMUnavailable(
                f"The model returned an empty response (finish_reason={reason}).{hint} "
                "Try a specific model instead of a router like openrouter/free.")
        if not content or not content.strip():
            raise LLMUnavailable("The model returned an empty response.")
        return content
