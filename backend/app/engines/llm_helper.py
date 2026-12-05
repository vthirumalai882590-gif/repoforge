"""Optional LLM enrichment helper for custom Python repositories (gracefully falls back to deterministic AST)."""

from __future__ import annotations

import json
from app.core.config import get_settings


def suggest_gap_titles_with_llm(repo_name: str, symbol_summaries: list[str]) -> list[dict[str, str]] | None:
    """Optionally enrich feature gap hypotheses using Gemini or OpenAI when API key is configured."""
    settings = get_settings()
    if not settings.llm_available:
        return None

    prompt = (
        f"You are analyzing repository `{repo_name}` to propose original new feature-development tasks "
        f"(never bug fixes). Based strictly on these AST symbols:\n"
        + "\n".join(symbol_summaries[:12])
        + '\nReturn a JSON array of up to 3 objects with keys "title" and "reason".'
    )

    try:
        if settings.gemini_api_key:
            import google.generativeai as genai  # type: ignore

            genai.configure(api_key=settings.gemini_api_key)
            model = genai.GenerativeModel("gemini-2.0-flash")
            resp = model.generate_content(prompt)
            raw = resp.text.strip().strip("`").removeprefix("json").strip()
            parsed = json.loads(raw)
            if isinstance(parsed, list):
                return parsed
        elif settings.openai_api_key:
            from openai import OpenAI  # type: ignore

            client = OpenAI(api_key=settings.openai_api_key)
            resp = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
            )
            raw = (resp.choices[0].message.content or "").strip().strip("`").removeprefix("json").strip()
            parsed = json.loads(raw)
            if isinstance(parsed, list):
                return parsed
    except Exception:
        # Deterministic fallback guarantees unbreakable live execution
        return None
    return None
