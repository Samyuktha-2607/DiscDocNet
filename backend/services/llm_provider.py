"""Modular LLM provider abstraction for the DiscDockNet Research Assistant."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
import os
from pathlib import Path
import time
from typing import Any, Dict, List, Optional, Tuple

from dotenv import load_dotenv
import httpx

BACKEND_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BACKEND_DIR.parent

# Load optional local .env files without overriding already-set process environment variables.
load_dotenv(PROJECT_ROOT / ".env", override=False)
load_dotenv(BACKEND_DIR / ".env", override=False)

DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"
DEFAULT_GEMINI_FALLBACK_MODEL = "gemini-flash-lite-latest"
GEMINI_API_BASE_URL = "https://generativelanguage.googleapis.com/v1beta"
TRANSIENT_HTTP_STATUSES = {429, 502, 503, 504}


@dataclass
class LLMStatus:
    """Configuration state reported to API callers without exposing secret values."""

    provider: str
    model: str
    configured: bool
    api_key_env_var: str
    message: str


@dataclass
class LLMGenerationResult:
    """Structured output from a provider completion call."""

    text: str
    provider: str
    model: str


class LLMConfigurationError(RuntimeError):
    """Raised when required LLM API credentials are missing or invalid."""


class LLMProviderError(RuntimeError):
    """Raised when an upstream LLM provider call fails or returns an invalid payload."""


class LLMProvider(ABC):
    """Abstract interface so additional LLM providers can be added without modifying routes."""

    provider_name: str

    @abstractmethod
    def get_status(self) -> LLMStatus:
        """Return non-sensitive configuration status for this provider."""

    @abstractmethod
    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        history: Optional[List[Dict[str, str]]] = None,
    ) -> LLMGenerationResult:
        """Generate a completion using the configured provider."""


class GeminiLLMProvider(LLMProvider):
    """Google Gemini REST API implementation with transient-503 retry & fallback support."""

    provider_name = "gemini"

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        fallback_model: Optional[str] = "__AUTO__",
        base_url: str = GEMINI_API_BASE_URL,
        timeout_seconds: float = 30.0,
        retry_delay_seconds: float = 0.75,
        transport: Optional[httpx.BaseTransport] = None,
    ) -> None:
        self._explicit_api_key = api_key
        self._explicit_model = model
        self._explicit_fallback_model = fallback_model
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self.retry_delay_seconds = retry_delay_seconds
        self._transport = transport

    @property
    def api_key(self) -> str:
        if self._explicit_api_key is not None:
            return self._explicit_api_key.strip()
        return (os.getenv("GEMINI_API_KEY") or "").strip()

    @property
    def model(self) -> str:
        if self._explicit_model is not None:
            return self._explicit_model.strip() or DEFAULT_GEMINI_MODEL
        return (os.getenv("GEMINI_MODEL") or DEFAULT_GEMINI_MODEL).strip()

    @property
    def fallback_model(self) -> Optional[str]:
        if self._explicit_fallback_model != "__AUTO__":
            return (self._explicit_fallback_model or "").strip() or None
        env_fb = os.getenv("GEMINI_FALLBACK_MODEL")
        if env_fb is not None:
            return env_fb.strip() or None
        return DEFAULT_GEMINI_FALLBACK_MODEL

    def get_status(self) -> LLMStatus:
        configured = bool(self.api_key)
        if configured:
            msg = (
                f"Gemini API credentials configured via GEMINI_API_KEY (model: {self.model})."
            )
        else:
            msg = (
                "GEMINI_API_KEY is not configured. Responses currently use live SQLite database "
                "retrieval only. Note: a Gemini Pro consumer subscription does not include a "
                "Gemini API key; obtain an API key separately from Google AI Studio and set GEMINI_API_KEY."
            )
        return LLMStatus(
            provider=self.provider_name,
            model=self.model,
            configured=configured,
            api_key_env_var="GEMINI_API_KEY",
            message=msg,
        )

    def _candidate_models(self) -> List[str]:
        primary = self.model
        fb = self.fallback_model
        models = [primary]
        if fb and fb != primary:
            models.append(fb)
        return models

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        history: Optional[List[Dict[str, str]]] = None,
    ) -> LLMGenerationResult:
        key = self.api_key
        if not key:
            raise LLMConfigurationError(
                "GEMINI_API_KEY is missing. Set GEMINI_API_KEY in the backend environment "
                "(a Gemini Pro subscription alone does not grant an API key)."
            )

        contents: List[Dict[str, Any]] = []
        for turn in history or []:
            role = "model" if turn.get("role") == "assistant" else "user"
            text = (turn.get("content") or "").strip()
            if text:
                contents.append({"role": role, "parts": [{"text": text}]})

        contents.append({"role": "user", "parts": [{"text": user_prompt}]})

        payload: Dict[str, Any] = {
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": contents,
            "generationConfig": {
                "temperature": 0.35,
                "maxOutputTokens": 2048,
            },
        }

        last_error: Optional[LLMProviderError] = None
        candidates = self._candidate_models()

        with httpx.Client(timeout=self.timeout_seconds, transport=self._transport) as client:
            for model_idx, target_model in enumerate(candidates):
                endpoint = f"{self.base_url}/models/{target_model}:generateContent"
                max_attempts = 2 if model_idx == 0 else 1

                for attempt in range(max_attempts):
                    try:
                        response = client.post(
                            endpoint,
                            headers={
                                "Content-Type": "application/json",
                                "x-goog-api-key": key,
                            },
                            json=payload,
                        )
                    except httpx.TimeoutException:
                        last_error = LLMProviderError(
                            f"Gemini API request timed out after {self.timeout_seconds:.0f}s."
                        )
                        if attempt + 1 < max_attempts and self.retry_delay_seconds > 0:
                            time.sleep(self.retry_delay_seconds)
                        continue
                    except httpx.HTTPError as exc:
                        raise LLMProviderError(
                            f"Network error contacting Gemini API: {exc.__class__.__name__}."
                        ) from exc

                    if response.status_code in {401, 403}:
                        raise LLMConfigurationError(
                            "Gemini API rejected the configured GEMINI_API_KEY (authentication/permission error)."
                        )

                    if response.status_code in TRANSIENT_HTTP_STATUSES:
                        detail = _extract_error_message(response)
                        if response.status_code == 429:
                            last_error = LLMProviderError(
                                "Gemini API quota or rate limit exceeded (HTTP 429). Please retry later or check billing/quota."
                            )
                        else:
                            last_error = LLMProviderError(
                                f"Gemini API returned HTTP {response.status_code}: {detail}"
                            )
                        if attempt + 1 < max_attempts and self.retry_delay_seconds > 0:
                            time.sleep(self.retry_delay_seconds * (attempt + 1))
                        continue

                    if response.status_code >= 400:
                        detail = _extract_error_message(response)
                        last_error = LLMProviderError(
                            f"Gemini API returned HTTP {response.status_code}: {detail}"
                        )
                        break

                    try:
                        body = response.json()
                    except ValueError as exc:
                        raise LLMProviderError("Gemini API returned invalid JSON.") from exc

                    text = _extract_gemini_text(body)
                    if not text:
                        raise LLMProviderError("Gemini API returned an empty completion.")

                    return LLMGenerationResult(
                        text=text,
                        provider=self.provider_name,
                        model=target_model,
                    )

        assert last_error is not None
        raise last_error


def _extract_error_message(response: httpx.Response) -> str:
    try:
        data = response.json()
        err = data.get("error")
        if isinstance(err, dict) and err.get("message"):
            return str(err["message"])
    except ValueError:
        pass
    return (response.text or response.reason_phrase or "Unknown error")[:240]


def _extract_gemini_text(body: Dict[str, Any]) -> str:
    candidates = body.get("candidates") or []
    if not candidates:
        return ""
    content = candidates[0].get("content") or {}
    parts = content.get("parts") or []
    chunks = [str(p.get("text", "")).strip() for p in parts if p.get("text")]
    return "\n".join(c for c in chunks if c).strip()


def get_llm_provider(provider_name: Optional[str] = None) -> LLMProvider:
    """Factory returning the configured LLM provider implementation."""
    selected = (
        provider_name or os.getenv("DISCDOCKNET_LLM_PROVIDER") or "gemini"
    ).strip().lower()

    if selected == "gemini":
        return GeminiLLMProvider()

    raise LLMConfigurationError(
        f"Unsupported LLM provider '{selected}'. Supported providers: gemini."
    )
