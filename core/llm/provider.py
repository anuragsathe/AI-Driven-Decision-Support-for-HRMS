"""Primary Gemini provider with automatic Groq fallback."""

import os
from typing import Optional, Type

from dotenv import load_dotenv
from google import genai
from google.genai import types
from langchain_groq import ChatGroq


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")


def _extract_text(response) -> str:
    content = getattr(response, "text", None)
    if isinstance(content, str) and content.strip():
        return content.strip()

    content = getattr(response, "content", None)
    if isinstance(content, str) and content.strip():
        return content.strip()

    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict):
                text = block.get("text") or block.get("content")
                if text:
                    parts.append(str(text))
        if parts:
            return "".join(parts).strip()
    return ""


def _invoke_groq(prompt: str, temperature: float, max_tokens: int) -> str:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("Groq fallback is not configured")

    model = ChatGroq(
        api_key=api_key,
        model=os.getenv("GROQ_FALLBACK_MODEL", GROQ_MODEL),
        temperature=temperature,
        max_tokens=max_tokens,
        reasoning_format="parsed",
    )
    return _extract_text(model.invoke(prompt))


def invoke_text(
    prompt: str,
    *,
    temperature: float = 0.7,
    max_tokens: int = 500,
    response_schema: Optional[Type] = None,
    force_groq: bool = False,
) -> str:
    """Invoke Gemini first, then Groq for API, timeout, or service failures."""
    if not force_groq:
        api_key = os.getenv("GEMINI_API_KEY")
        if api_key:
            try:
                client = genai.Client(api_key=api_key)
                config = types.GenerateContentConfig(
                    temperature=temperature,
                    max_output_tokens=max_tokens,
                    http_options=types.HttpOptions(timeout=30000),
                )
                if response_schema is not None:
                    config.response_mime_type = "application/json"
                    config.response_schema = response_schema

                response = client.models.generate_content(
                    model=os.getenv("GEMINI_MODEL", GEMINI_MODEL),
                    contents=prompt,
                    config=config,
                )
                text = _extract_text(response)
                if text:
                    return text
                raise RuntimeError("Gemini returned an empty response")
            except Exception:
                # Deliberately do not log or expose provider error details: they may contain credentials.
                pass

    try:
        return _invoke_groq(prompt, temperature, max_tokens)
    except Exception as fallback_error:
        raise RuntimeError("Both configured LLM providers failed") from fallback_error
