#!/usr/bin/env python3
"""Ollama MCP Server - 8 tools for text, vision, thinking, web search, and board of advisors.

Register in your Claude Code MCP config (see SETUP.md) so it loads on every session.
Cloud models (`*-cloud`) run on Ollama's servers and are free with a signed-in account;
local models (e.g. smollm) run on your machine as an offline fallback.

Requirements: `pip install mcp` and a running Ollama daemon at http://127.0.0.1:11434.
The default model names below reflect one working roster - adjust them to the models
you actually have (run the `ollama_list_models` tool or `ollama list` to check).
"""

import asyncio
import base64
import json
import re
import urllib.request
from pathlib import Path
from typing import Optional

from mcp.server.fastmcp import FastMCP

OLLAMA_BASE = "http://127.0.0.1:11434"

mcp = FastMCP(
    "ollama",
    instructions=(
        "Ollama MCP server with 8 tools: generate, vision, summarize, translate, "
        "web_search, think, board (multi-model advisory), and list_models. "
        "All cloud models are free. Use ollama_board for multi-perspective analysis. "
        "PII is auto-scrubbed on all outbound prompts unless pii=False."
    ),
)

# ---------------------------------------------------------------------------
# Thinking strategies (mirrored from thinking-mcp)
# ---------------------------------------------------------------------------
STRATEGIES = {
    "coding": {
        "name": "Coding",
        "phases": [
            "Understand Requirements - Clarify inputs, outputs, constraints, edge cases.",
            "Identify Patterns - Search for existing code and patterns to reuse.",
            "Design Approach - Outline solution structure, interfaces, data flow.",
            "Implement - Write minimal, focused code. No over-engineering.",
            "Review Edge Cases - Check error handling, boundaries, security.",
            "Test Plan - Define verification steps and test cases.",
        ],
    },
    "architecture": {
        "name": "Architecture",
        "phases": [
            "Define Constraints - Requirements: performance, scale, budget, timeline, compliance.",
            "Map Components - Identify all system components and responsibilities.",
            "Identify Interfaces - APIs, events, data formats, protocols.",
            "Evaluate Trade-offs - Compare: complexity, cost, performance, maintainability.",
            "Design Solution - Commit to architecture, document key decisions.",
            "Validate Assumptions - Stress-test against failure modes and growth.",
        ],
    },
    "debugging": {
        "name": "Debugging",
        "phases": [
            "Reproduce Issue - Confirm the bug, document exact steps.",
            "Isolate Scope - Narrow down which component, file, or function.",
            "Form Hypothesis - List top candidates for root cause.",
            "Test Hypothesis - Add logging, inspect state, modify code to test.",
            "Identify Root Cause - Confirm actual cause vs symptoms.",
            "Verify Fix - Apply fix, confirm resolution, check for regressions.",
        ],
    },
    "client-research": {
        "name": "Client Research",
        "phases": [
            "Define Objective - What question needs answering? What decision does this inform?",
            "Identify Sources - Public filings, social media, news, industry reports.",
            "Gather Data - Collect from sources, note credibility and recency.",
            "Analyze Patterns - Trends, gaps, strengths, weaknesses, positioning.",
            "Synthesize Findings - Coherent insights, separate facts from interpretation.",
            "Formulate Recommendations - Actionable recommendations with rationale.",
        ],
    },
    "general": {
        "name": "General (OODA)",
        "phases": [
            "Observe - Gather information. What do you see? What data is available?",
            "Orient - Analyze observations. How does this fit what you know?",
            "Decide - Choose a course of action based on analysis.",
            "Act - Execute the decision, observe results.",
        ],
    },
}

# ---------------------------------------------------------------------------
# PII Scrubber
# ---------------------------------------------------------------------------
class PIIScrubber:
    """In-memory PII replacement. Scrubs before sending, restores after receiving."""

    def __init__(self):
        self._map: dict[str, str] = {}
        self._reverse: dict[str, str] = {}
        self._counters: dict[str, int] = {"EMAIL": 0, "PHONE": 0, "UPN": 0}

    def _replace(self, category: str, value: str) -> str:
        if value in self._map:
            return self._map[value]
        self._counters[category] += 1
        token = f"[{category}_{self._counters[category]}]"
        self._map[value] = token
        self._reverse[token] = value
        return token

    def scrub(self, text: str) -> str:
        # Emails
        text = re.sub(
            r"\b[\w.-]+@[\w.-]+\.\w{2,}\b",
            lambda m: self._replace("EMAIL", m.group()),
            text,
        )
        # Phone numbers (international + Swiss formats)
        text = re.sub(
            r"(?:\+\d{1,3}[\s.-]?)?\(?\d{2,4}\)?[\s.-]?\d{3}[\s.-]?\d{2,4}[\s.-]?\d{0,4}",
            lambda m: self._replace("PHONE", m.group()) if len(m.group()) >= 10 else m.group(),
            text,
        )
        return text

    def restore(self, text: str) -> str:
        for token, original in self._reverse.items():
            text = text.replace(token, original)
        return text


# ---------------------------------------------------------------------------
# Ollama HTTP client
# ---------------------------------------------------------------------------
def _ollama_chat(
    model: str,
    messages: list[dict],
    temperature: float = 0.3,
    timeout: int = 180,
) -> str:
    """Call Ollama chat API. Returns content string."""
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
    try:
        resp = urllib.request.urlopen(req, timeout=timeout)
        result = json.loads(resp.read())
        return result["message"]["content"]
    except Exception as e:
        return f"[Ollama error: {e}]"


def _ollama_available() -> bool:
    try:
        urllib.request.urlopen(f"{OLLAMA_BASE}/api/tags", timeout=5)
        return True
    except Exception:
        return False


def _apply_pii(text: str, pii: bool, scrubber: PIIScrubber) -> tuple[str, PIIScrubber]:
    """Scrub PII if enabled. Returns (cleaned_text, scrubber)."""
    if pii:
        return scrubber.scrub(text), scrubber
    return text, scrubber


# ---------------------------------------------------------------------------
# Tool 1: Generate
# ---------------------------------------------------------------------------
@mcp.tool()
def ollama_generate(
    prompt: str,
    model: str = "gemma4:31b-cloud",
    system: str = "",
    temperature: float = 0.3,
    pii: bool = True,
) -> str:
    """Generate text using an Ollama model. Default: gemma4:31b-cloud (fast).
    Use deepseek-v3.1:671b-cloud for deep reasoning, qwen3.5:397b-cloud for multilingual.
    PII (emails, phones) is auto-scrubbed unless pii=False."""
    scrubber = PIIScrubber()
    clean_prompt, scrubber = _apply_pii(prompt, pii, scrubber)
    clean_system, scrubber = _apply_pii(system, pii, scrubber) if system else (system, scrubber)

    messages = []
    if clean_system:
        messages.append({"role": "system", "content": clean_system})
    messages.append({"role": "user", "content": clean_prompt})

    result = _ollama_chat(model, messages, temperature)
    return scrubber.restore(result) if pii else result


# ---------------------------------------------------------------------------
# Tool 2: Vision
# ---------------------------------------------------------------------------
@mcp.tool()
def ollama_vision(
    image_path: str,
    prompt: str = "Analyze this image. Extract all text, describe layout, assess UX quality, suggest improvements.",
    model: str = "gemma4:31b-cloud",
    pii: bool = True,
) -> str:
    """Analyze an image using a vision-capable Ollama model.
    Supports: gemma4:31b-cloud, qwen3.5:397b-cloud, kimi-k2.5:cloud, glm-5:cloud.
    Pass absolute path to image file (PNG, JPG, etc)."""
    path = Path(image_path)
    if not path.exists():
        return f"[Error: File not found: {image_path}]"

    img_bytes = path.read_bytes()
    # Resize check - warn if very large
    if len(img_bytes) > 10_000_000:
        return "[Error: Image too large (>10MB). Resize before analyzing.]"

    img_b64 = base64.b64encode(img_bytes).decode()

    scrubber = PIIScrubber()
    clean_prompt = scrubber.scrub(prompt) if pii else prompt

    messages = [{"role": "user", "content": clean_prompt, "images": [img_b64]}]
    result = _ollama_chat(model, messages, temperature=0.3, timeout=90)
    return scrubber.restore(result) if pii else result


# ---------------------------------------------------------------------------
# Tool 3: Summarize
# ---------------------------------------------------------------------------
@mcp.tool()
def ollama_summarize(
    text: str,
    max_words: int = 200,
    model: str = "gemma4:31b-cloud",
    pii: bool = True,
) -> str:
    """Summarize text concisely. Default: gemma4:31b-cloud."""
    scrubber = PIIScrubber()
    clean_text = scrubber.scrub(text) if pii else text

    messages = [
        {"role": "system", "content": "You are a concise summarizer. Be factual and direct."},
        {"role": "user", "content": f"Summarize in under {max_words} words:\n\n{clean_text}"},
    ]
    result = _ollama_chat(model, messages, temperature=0.1)
    return scrubber.restore(result) if pii else result


# ---------------------------------------------------------------------------
# Tool 4: Translate
# ---------------------------------------------------------------------------
@mcp.tool()
def ollama_translate(
    text: str,
    target_lang: str,
    model: str = "qwen3.5:397b-cloud",
    pii: bool = True,
) -> str:
    """Translate text to target language. Best for DE/EN/FR.
    Default: qwen3.5:397b-cloud (strongest multilingual)."""
    scrubber = PIIScrubber()
    clean_text = scrubber.scrub(text) if pii else text

    messages = [
        {"role": "system", "content": f"Translate to {target_lang}. Preserve tone, formatting, and meaning. Return only the translation."},
        {"role": "user", "content": clean_text},
    ]
    result = _ollama_chat(model, messages, temperature=0.2)
    return scrubber.restore(result) if pii else result


# ---------------------------------------------------------------------------
# Tool 5: Web Search
# ---------------------------------------------------------------------------
@mcp.tool()
def ollama_web_search(
    query: str,
    model: str = "qwen3.5:397b-cloud",
    pii: bool = True,
) -> str:
    """Search the web using Ollama's built-in web search capability.
    The model will search, retrieve results, and reason over them.
    Default: qwen3.5:397b-cloud."""
    scrubber = PIIScrubber()
    clean_query = scrubber.scrub(query) if pii else query

    # Use Ollama's tool calling with web_search
    payload = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": clean_query}],
        "tools": [
            {
                "type": "function",
                "function": {
                    "name": "web_search",
                    "description": "Search the web for current information",
                    "parameters": {
                        "type": "object",
                        "properties": {"query": {"type": "string"}},
                        "required": ["query"],
                    },
                },
            }
        ],
        "stream": False,
        "options": {"temperature": 0.3},
    }).encode()

    req = urllib.request.Request(
        f"{OLLAMA_BASE}/api/chat",
        data=payload,
        headers={"Content-Type": "application/json"},
    )

    try:
        resp = urllib.request.urlopen(req, timeout=60)
        result = json.loads(resp.read())
        content = result.get("message", {}).get("content", "")
        tool_calls = result.get("message", {}).get("tool_calls", [])

        parts = []
        if content:
            parts.append(content)
        if tool_calls:
            parts.append(f"[Tool calls requested: {json.dumps(tool_calls, indent=2)}]")

        output = "\n".join(parts) if parts else "[No results]"
        return scrubber.restore(output) if pii else output
    except Exception as e:
        return f"[Web search error: {e}]"


# ---------------------------------------------------------------------------
# Tool 6: Think
# ---------------------------------------------------------------------------
@mcp.tool()
def ollama_think(
    strategy: str,
    question: str,
    context: str = "",
    model: str = "deepseek-v3.1:671b-cloud",
    pii: bool = True,
) -> str:
    """Structured advisory thinking using one of 5 strategies: coding, architecture,
    debugging, client-research, general. Sends a rich prompt with all phase guidance
    to a heavy model (default: deepseek-v3.1:671b-cloud) for thorough analysis.
    Returns structured analysis covering all phases."""
    if strategy not in STRATEGIES:
        valid = ", ".join(STRATEGIES.keys())
        return f"[Unknown strategy '{strategy}'. Valid: {valid}]"

    strat = STRATEGIES[strategy]
    phases_text = "\n".join(f"  {i+1}. {p}" for i, p in enumerate(strat["phases"]))

    system_prompt = (
        f"You are an expert advisor following the {strat['name']} thinking framework.\n\n"
        f"PHASES:\n{phases_text}\n\n"
        f"Think through ALL phases systematically for the given question. "
        f"Be thorough, structured, and specific. Address each phase explicitly."
    )

    scrubber = PIIScrubber()
    clean_question = scrubber.scrub(question) if pii else question
    clean_context = scrubber.scrub(context) if pii and context else context

    user_msg = clean_question
    if clean_context:
        user_msg = f"Context: {clean_context}\n\nQuestion: {clean_question}"

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_msg},
    ]
    result = _ollama_chat(model, messages, temperature=0.4, timeout=120)
    return scrubber.restore(result) if pii else result


# ---------------------------------------------------------------------------
# Tool 7: Board of Advisors (map-reduce)
# ---------------------------------------------------------------------------
@mcp.tool()
def ollama_board(
    question: str,
    context: str = "",
    models: str = "",
    pii: bool = True,
    reduce: bool = False,
    map_timeout: int = 45,
) -> str:
    """Board of advisors - queries multiple Ollama models in parallel and returns
    all perspectives for Opus to synthesize.

    Stage 1 (MAP): N models answer concisely in parallel (default: 45s timeout each)
    Stage 2 (REDUCE, optional): 2 aggregators condense results - set reduce=True to enable.
      WARNING: reduce=True adds ~120s and will hit the MCP timeout. Only use outside Claude.
    Stage 3: Opus receives all perspectives and synthesizes.

    models: comma-separated list (default: all cloud models).
    map_timeout: per-model HTTP timeout in seconds (asyncio wrapper = map_timeout + 5).
    """
    import time

    if models:
        model_list = [m.strip() for m in models.split(",")]
    else:
        model_list = [
            "deepseek-v3.1:671b-cloud",
            "qwen3.5:397b-cloud",
            "gpt-oss:120b-cloud",
            "gpt-oss:20b-cloud",
            "kimi-k2.5:cloud",
            "minimax-m2.7:cloud",
            "gemma4:31b-cloud",
        ]

    aggregators = ["deepseek-v3.1:671b-cloud", "qwen3.5:397b-cloud"]

    scrubber = PIIScrubber()
    clean_question = scrubber.scrub(question) if pii else question
    clean_context = scrubber.scrub(context) if pii and context else context

    user_msg = clean_question
    if clean_context:
        user_msg = f"Context: {clean_context}\n\nQuestion: {clean_question}"

    # MAP: brief concise response to stay within MCP timeout
    map_system = "Answer in 3-5 sentences. Be direct, concrete, and specific. No preamble."
    map_messages = [
        {"role": "system", "content": map_system},
        {"role": "user", "content": user_msg},
    ]

    async def _query_model(model_name: str) -> tuple[str, str, float]:
        loop = asyncio.get_event_loop()
        t0 = loop.time()
        try:
            result = await asyncio.wait_for(
                loop.run_in_executor(
                    None,
                    lambda: _ollama_chat(
                        model_name,
                        map_messages,
                        temperature=0.4,
                        timeout=map_timeout,
                    ),
                ),
                timeout=map_timeout + 5,
            )
            elapsed = loop.time() - t0
            return model_name, result, elapsed
        except Exception as e:
            elapsed = loop.time() - t0
            return model_name, f"[Failed: {e}]", elapsed

    async def _query_model_reduce(model_name: str, prompt: str) -> tuple[str, str]:
        loop = asyncio.get_event_loop()
        try:
            result = await asyncio.wait_for(
                loop.run_in_executor(
                    None,
                    lambda: _ollama_chat(
                        model_name,
                        [{"role": "user", "content": prompt}],
                        temperature=0.3,
                        timeout=180,
                    ),
                ),
                timeout=190,
            )
            return model_name, result
        except Exception as e:
            return model_name, f"[Aggregation failed: {e}]"

    async def _run_board():
        tasks = [_query_model(m) for m in model_list]
        raw_results = await asyncio.gather(*tasks)

        def _is_failed(r: str) -> bool:
            return r.startswith("[Failed") or r.startswith("[Ollama error")

        succeeded = sum(1 for _, r, _ in raw_results if not _is_failed(r))
        failed = len(raw_results) - succeeded

        if succeeded == 0:
            return f"[All {len(model_list)} models failed. Is Ollama running?]"

        header = (
            f"Board of Advisors - {succeeded}/{len(model_list)} models responded"
            + (f" ({failed} failed)" if failed else "")
        )

        if not reduce:
            # MAP-only: return all responses for Opus to synthesize directly
            output_parts = [header, "Synthesize the perspectives below.\n"]
            for name, response, elapsed in raw_results:
                if not _is_failed(response):
                    output_parts.append(f"--- {name} ({elapsed:.1f}s) ---")
                    output_parts.append(response)
                    output_parts.append("")
            return "\n".join(output_parts)

        # REDUCE stage (opt-in - will exceed MCP timeout when called via Claude)
        raw_text = "\n\n".join(
            f"--- {name} ({elapsed:.1f}s) ---\n{response}"
            for name, response, elapsed in raw_results
            if not _is_failed(response)
        )
        agg_prompt = (
            f"You received {succeeded} expert opinions on a question. "
            f"Summarize the consensus, highlight key disagreements, "
            f"flag any claims that seem unsupported or contradictory. Be concise.\n\n"
            f"ORIGINAL QUESTION: {user_msg}\n\n"
            f"EXPERT RESPONSES:\n{raw_text}"
        )
        agg_tasks = [_query_model_reduce(agg, agg_prompt) for agg in aggregators]
        agg_results = await asyncio.gather(*agg_tasks)

        output_parts = [header, ""]
        for i, (agg_name, agg_response) in enumerate(agg_results, 1):
            output_parts.append(f"=== Aggregator {i}: {agg_name} ===")
            output_parts.append(agg_response)
            output_parts.append("")
        return "\n".join(output_parts)

    # Run the async board - fix: lambda prevents coroutine creation in outer thread
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                result = pool.submit(lambda: asyncio.run(_run_board())).result()
        else:
            result = asyncio.run(_run_board())
    except Exception:
        result = asyncio.run(_run_board())

    return scrubber.restore(result) if pii else result


# ---------------------------------------------------------------------------
# Tool 8: List Models
# ---------------------------------------------------------------------------
@mcp.tool()
def ollama_list_models() -> str:
    """List all available Ollama models (cloud and local)."""
    try:
        resp = urllib.request.urlopen(f"{OLLAMA_BASE}/api/tags", timeout=10)
        data = json.loads(resp.read())
        models = data.get("models", [])
        if not models:
            return "[No models found. Is Ollama running?]"

        lines = ["Available Ollama models:", ""]
        for m in models:
            name = m.get("name", "unknown")
            size = m.get("size", 0)
            size_str = f"{size / 1e9:.1f}GB" if size > 0 else "cloud"
            lines.append(f"  {name:35s} {size_str}")
        return "\n".join(lines)
    except Exception as e:
        return f"[Error listing models: {e}]"


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    if not _ollama_available():
        import sys
        print("Warning: Ollama not available at", OLLAMA_BASE, file=sys.stderr)
    mcp.run()
