"""Unified model backend abstraction for Anthropic, OpenAI, and Google Gemini."""

import logging
import os
import time

import anthropic
import openai
from google import genai

logger = logging.getLogger(__name__)

# Provider routing
_PROVIDER_MAP = {
    "claude-sonnet-4-20250514": "anthropic",
    "gpt-4o": "openai",
    "gemini-2.0-flash": "openrouter",  # Google API spending cap hit; routed via OpenRouter
    "gemini-2.5-flash": "openrouter",  # Google API spending cap hit; routed via OpenRouter
    "gemini-2.5-pro": "google",
    "anthropic/claude-sonnet-4": "openrouter",
    "anthropic/claude-4-sonnet": "openrouter",
    "openai/gpt-4o": "openrouter",
}

# Lazy-initialized clients
_anthropic_client = None
_openai_client = None
_gemini_client = None
_openrouter_client = None


def _get_anthropic_client() -> anthropic.Anthropic:
    global _anthropic_client
    if _anthropic_client is None:
        _anthropic_client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    return _anthropic_client


def _get_openai_client() -> openai.OpenAI:
    global _openai_client
    if _openai_client is None:
        _openai_client = openai.OpenAI(api_key=os.environ["OPENAI_API_KEY"])
    return _openai_client


def _get_openrouter_client() -> openai.OpenAI:
    global _openrouter_client
    if _openrouter_client is None:
        api_key = os.environ.get("OPENROUTER_API_KEY")
        if not api_key:
            raise RuntimeError("OPENROUTER_API_KEY not set")
        _openrouter_client = openai.OpenAI(base_url="https://openrouter.ai/api/v1", api_key=api_key)
    return _openrouter_client


def _get_gemini_client() -> genai.Client:
    global _gemini_client
    if _gemini_client is None:
        api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY or GOOGLE_API_KEY not set")
        _gemini_client = genai.Client(api_key=api_key)
    return _gemini_client


def _call_with_backoff(fn, max_retries: int = 6):
    """Call fn() with exponential backoff on rate-limit or transient errors."""
    for attempt in range(max_retries + 1):
        try:
            return fn()
        except (
            anthropic.RateLimitError,
            openai.RateLimitError,
            Exception,
        ) as e:
            # Only retry on rate-limit or transient server errors
            is_rate_limit = isinstance(e, (anthropic.RateLimitError, openai.RateLimitError))
            is_server_error = "500" in str(e) or "503" in str(e) or "overloaded" in str(e).lower()
            is_google_rate = "429" in str(e) or "quota" in str(e).lower() or "resource" in str(e).lower()
            is_timeout = "timeout" in str(e).lower() or "timed out" in str(e).lower()
            is_null_content = "null content" in str(e).lower() or "got null" in str(e).lower()

            if not (is_rate_limit or is_server_error or is_google_rate or is_timeout or is_null_content):
                raise

            if attempt == max_retries:
                raise

            wait = min(2 ** (attempt + 1), 60)  # Cap at 60 seconds
            logger.warning(f"Retry {attempt + 1}/{max_retries} after {wait}s: {type(e).__name__}: {e}")
            time.sleep(wait)


def _chat_anthropic(model_id: str, messages: list[dict], temperature: float, system: str | None) -> str:
    client = _get_anthropic_client()

    kwargs = {
        "model": model_id,
        "max_tokens": 4096,
        "messages": messages,
        "temperature": temperature,
    }
    if system:
        kwargs["system"] = system

    def _call():
        return client.messages.create(**kwargs)

    response = _call_with_backoff(_call)
    version = getattr(response, "model", model_id)
    logger.info(f"Anthropic model version: {version}")
    return response.content[0].text


def _chat_openai(model_id: str, messages: list[dict], temperature: float, system: str | None) -> str:
    client = _get_openai_client()

    api_messages = []
    if system:
        api_messages.append({"role": "system", "content": system})
    api_messages.extend(messages)

    def _call():
        return client.chat.completions.create(
            model=model_id,
            messages=api_messages,
            temperature=temperature,
            max_tokens=4096,
        )

    response = _call_with_backoff(_call)
    version = getattr(response, "model", model_id)
    logger.info(f"OpenAI model version: {version}")
    return response.choices[0].message.content


def _chat_google(model_id: str, messages: list[dict], temperature: float, system: str | None) -> str:
    client = _get_gemini_client()

    # Convert messages to Gemini format
    contents = []
    for msg in messages:
        role = "user" if msg["role"] == "user" else "model"
        text = msg["content"] or "(empty response)"  # Gemini requires non-empty content
        contents.append({"role": role, "parts": [{"text": text}]})

    config = genai.types.GenerateContentConfig(
        temperature=temperature,
        max_output_tokens=4096,
    )
    if system:
        config.system_instruction = system

    def _call():
        return client.models.generate_content(
            model=model_id,
            contents=contents,
            config=config,
        )

    response = _call_with_backoff(_call)
    logger.info(f"Gemini model: {model_id}")
    text = response.text
    if not text:
        raise ValueError(f"Gemini returned empty/null content for model {model_id}")
    return text


_OPENROUTER_MODEL_MAP = {
    "gemini-2.5-flash": "google/gemini-2.5-flash",
    "gemini-2.0-flash": "google/gemini-2.0-flash-001",
}


def _chat_openrouter(model_id: str, messages: list[dict], temperature: float, system: str | None, max_tokens: int = 4096) -> str:
    client = _get_openrouter_client()
    # Map short model names to OpenRouter model IDs
    api_model = _OPENROUTER_MODEL_MAP.get(model_id, model_id)

    api_messages = []
    if system:
        api_messages.append({"role": "system", "content": system})
    api_messages.extend(messages)

    def _call():
        resp = client.chat.completions.create(
            model=api_model,
            messages=api_messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        content = resp.choices[0].message.content
        if content is None:
            raise ValueError(f"OpenRouter returned null content for model {api_model}")
        return resp

    response = _call_with_backoff(_call)
    version = getattr(response, "model", api_model)
    logger.info(f"OpenRouter model version: {version}")
    return response.choices[0].message.content


def chat(model_id: str, messages: list[dict], temperature: float = 0.0, system: str | None = None, max_tokens: int = 4096) -> str:
    """Send messages and return the assistant's response text.

    messages = [{"role": "user"|"assistant", "content": "..."}]
    """
    provider = _PROVIDER_MAP.get(model_id)
    if provider is None:
        # Try prefix matching
        if "/" in model_id:
            provider = "openrouter"
        elif model_id.startswith("claude"):
            provider = "anthropic"
        elif model_id.startswith("gpt"):
            provider = "openai"
        elif model_id.startswith("gemini"):
            provider = "google"
        else:
            raise ValueError(f"Unknown model_id: {model_id}")

    if provider == "anthropic":
        return _chat_anthropic(model_id, messages, temperature, system)
    elif provider == "openai":
        return _chat_openai(model_id, messages, temperature, system)
    elif provider == "google":
        return _chat_google(model_id, messages, temperature, system)
    elif provider == "openrouter":
        return _chat_openrouter(model_id, messages, temperature, system, max_tokens=max_tokens)
    else:
        raise ValueError(f"Unknown provider: {provider}")
