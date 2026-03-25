"""Unified model backend abstraction for Anthropic, OpenAI, and Google Gemini."""

import logging
import os
import time

import anthropic
import openai
import google.generativeai as genai

logger = logging.getLogger(__name__)

# Provider routing
_PROVIDER_MAP = {
    "claude-sonnet-4-20250514": "anthropic",
    "gpt-4o": "openai",
    "gemini-2.0-flash": "google",
    "gemini-2.5-flash": "google",
}

# Lazy-initialized clients
_anthropic_client = None
_openai_client = None
_gemini_configured = False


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


def _configure_gemini():
    global _gemini_configured
    if not _gemini_configured:
        genai.configure(api_key=os.environ["GEMINI_API_KEY"])
        _gemini_configured = True


def _call_with_backoff(fn, max_retries: int = 3):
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

            if not (is_rate_limit or is_server_error or is_google_rate):
                raise

            if attempt == max_retries:
                raise

            wait = 2 ** (attempt + 1)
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
    _configure_gemini()

    model = genai.GenerativeModel(
        model_name=model_id,
        system_instruction=system if system else None,
        generation_config=genai.GenerationConfig(
            temperature=temperature,
            max_output_tokens=4096,
        ),
    )

    # Convert messages to Gemini format
    history = []
    for msg in messages[:-1]:
        role = "user" if msg["role"] == "user" else "model"
        history.append({"role": role, "parts": [msg["content"]]})

    chat_session = model.start_chat(history=history)
    last_msg = messages[-1]["content"]

    def _call():
        return chat_session.send_message(last_msg)

    response = _call_with_backoff(_call)
    # Gemini doesn't expose a version field the same way; log model name
    logger.info(f"Gemini model: {model_id}")
    return response.text


def chat(model_id: str, messages: list[dict], temperature: float = 0.0, system: str | None = None) -> str:
    """Send messages and return the assistant's response text.

    messages = [{"role": "user"|"assistant", "content": "..."}]
    """
    provider = _PROVIDER_MAP.get(model_id)
    if provider is None:
        # Try prefix matching
        if model_id.startswith("claude"):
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
    else:
        raise ValueError(f"Unknown provider: {provider}")
