"""Shared Ollama preprocessing helper for MCP servers.

Import this in any MCP server to add optional summarize/translate flags.
Falls back gracefully if Ollama is unavailable - returns raw data.
"""

import json
import urllib.request


OLLAMA_BASE = "http://127.0.0.1:11434"

# Default models per task
MODELS = {
    "summarize": "gemma4:31b-cloud",
    "translate": "qwen3.5:397b-cloud",
}


def _ollama_call(model: str, messages: list, temperature: float = 0.3, timeout: int = 60) -> str | None:
    """Call Ollama API. Returns None on failure (graceful fallback)."""
    try:
        payload = json.dumps({
            "model": model,
            "messages": messages,
            "stream": False,
            "options": {"temperature": temperature},
        }).encode()

        req = urllib.request.Request(
            f"{OLLAMA_BASE}/api/chat",
            data=payload,
            headers={"Content-Type": "application/json"},
        )
        resp = urllib.request.urlopen(req, timeout=timeout)
        result = json.loads(resp.read())
        return result["message"]["content"]
    except Exception:
        return None


def preprocess(
    text: str,
    summarize: bool = False,
    translate_to: str = "",
    max_words: int = 200,
) -> str:
    """Preprocess text through Ollama if flags are set. Falls back to raw text on failure.

    Args:
        text: Raw text from MCP tool
        summarize: If True, summarize to max_words
        translate_to: If set (e.g. "French"), translate the text
        max_words: Max words for summary (default 200)

    Returns:
        Preprocessed text, or raw text if Ollama is unavailable
    """
    if not summarize and not translate_to:
        return text

    result = text

    if summarize:
        summary = _ollama_call(
            MODELS["summarize"],
            [
                {"role": "system", "content": "You are a concise summarizer. Be factual and direct."},
                {"role": "user", "content": f"Summarize in under {max_words} words:\n\n{result}"},
            ],
            temperature=0.1,
        )
        if summary:
            result = summary

    if translate_to:
        translation = _ollama_call(
            MODELS["translate"],
            [
                {"role": "system", "content": f"Translate to {translate_to}. Preserve tone and meaning. Return only the translation."},
                {"role": "user", "content": result},
            ],
            temperature=0.2,
        )
        if translation:
            result = translation

    return result
