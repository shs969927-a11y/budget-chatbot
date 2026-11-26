"""Thin wrapper around the supported LLM providers.

All providers expose the same method:  chat(system, user, json_mode) -> str
Any provider error is raised as LLMError so the dialogue manager can report it
clearly and fall back to the offline parser instead of crashing.
"""
from __future__ import annotations

import time

import config


class LLMError(Exception):
    """Raised when the LLM call fails (network, auth, quota, timeout ...)."""


class BaseLLM:
    name = "base"

    def chat(self, system: str, user: str, json_mode: bool = False, temperature: float = 0.0) -> str:
        raise NotImplementedError


class OpenAICompatibleLLM(BaseLLM):
    """Works with Ollama, llama.cpp server, Groq, OpenAI, LM Studio ..."""

    def __init__(self, base_url: str, api_key: str, model: str):
        try:
            from openai import OpenAI
        except ImportError as exc:  # pragma: no cover
            raise LLMError("Package 'openai' is not installed (pip install openai)") from exc
        self.client = OpenAI(base_url=base_url, api_key=api_key or "none",
                             timeout=config.LLM_TIMEOUT_SECONDS, max_retries=1)
        self.model = model
        self.name = f"openai-compatible:{model}"

    def chat(self, system, user, json_mode=False, temperature=0.0):
        kwargs = {}
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}
        try:
            resp = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "system", "content": system},
                          {"role": "user", "content": user}],
                temperature=temperature,
                max_tokens=700,
                **kwargs,
            )
            text = resp.choices[0].message.content or ""
        except Exception as exc:  # network / auth / server errors
            raise LLMError(f"{type(exc).__name__}: {exc}") from exc
        if not text.strip():
            raise LLMError("Empty response from model")
        return text


class GeminiLLM(BaseLLM):
    def __init__(self, api_key: str, model: str):
        if not api_key:
            raise LLMError("GEMINI_API_KEY is missing. Put it in your .env file.")
        try:
            from google import genai
        except ImportError as exc:  # pragma: no cover
            raise LLMError("Package 'google-genai' is not installed (pip install google-genai)") from exc
        self._genai = genai
        self.client = genai.Client(api_key=api_key)
        self.model = model
        self.name = f"gemini:{model}"

    def chat(self, system, user, json_mode=False, temperature=0.0):
        from google.genai import types

        extra = {}
        if "2.5-flash" in self.model:
            # turn off "thinking" so the whole output budget is used for the answer (faster, no cut JSON)
            extra["thinking_config"] = types.ThinkingConfig(thinking_budget=0)
        cfg = types.GenerateContentConfig(
            system_instruction=system,
            temperature=temperature,
            max_output_tokens=2048,
            response_mime_type="application/json" if json_mode else "text/plain",
            **extra,
        )
        try:
            resp = self.client.models.generate_content(model=self.model, contents=user, config=cfg)
            text = resp.text or ""
        except Exception as exc:
            raise LLMError(f"{type(exc).__name__}: {exc}") from exc
        if not text.strip():
            raise LLMError("Empty response from model")
        return text


class NoLLM(BaseLLM):
    """Used when LLM_PROVIDER=rule. Every call fails so the rule parser is used."""

    name = "rule-based (no LLM)"

    def chat(self, system, user, json_mode=False, temperature=0.0):
        raise LLMError("LLM disabled (LLM_PROVIDER=rule)")


def get_llm(provider: str | None = None) -> BaseLLM:
    provider = (provider or config.LLM_PROVIDER).lower()
    if provider == "gemini":
        return GeminiLLM(config.GEMINI_API_KEY, config.GEMINI_MODEL)
    if provider == "openai":
        return OpenAICompatibleLLM(config.OPENAI_BASE_URL, config.OPENAI_API_KEY, config.OPENAI_MODEL)
    if provider == "rule":
        return NoLLM()
    raise LLMError(f"Unknown LLM_PROVIDER '{provider}'. Use gemini, openai or rule.")


def timed_chat(llm: BaseLLM, system: str, user: str, json_mode=False, temperature=0.0):
    """Helper returning (text, seconds) - used by the evaluation scripts."""
    start = time.time()
    text = llm.chat(system, user, json_mode=json_mode, temperature=temperature)
    return text, round(time.time() - start, 2)
