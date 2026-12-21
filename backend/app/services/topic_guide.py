"""Bounded, process-local cache. Only public syllabus text goes into the prompt."""

import asyncio
import uuid
from functools import lru_cache

from fastapi import HTTPException

from ai.llm import LLMUnavailableError
from app.services.ai_runtime import gemini_gateway

_guides: dict[tuple[uuid.UUID, str, str], str] = {}


@lru_cache(maxsize=512)
def _lock(topic_id: uuid.UUID) -> asyncio.Lock:
    return asyncio.Lock()


async def generate_guide(topic_id: uuid.UUID, title: str, summary: str) -> str:
    key = (topic_id, title, summary)
    async with _lock(topic_id):
        if key in _guides:
            return _guides[key]
        unavailable = "The guide is unavailable. Try the tutor or return later."
        if not gemini_gateway.enabled:
            raise HTTPException(503, unavailable)
        prompt = f"""Write a concise self-study guide for a computer science undergraduate.
Topic: {title}
Scope: {summary}
Use plain text, no links. Use these headings, each on its own line in this order:
Core idea
Worked example
Common mistake
Self-check
Answer
Show the steps in one concrete example. Ask one new question and explain its answer.
Stay within 500 words. Do not invent sources."""
        try:
            result = await gemini_gateway.generate_text(
                prompt,
                temperature=0.2,
                max_output_tokens=1800,
                thinking="low",
                timeout_s=25.0,
            )
        except (LLMUnavailableError, TimeoutError) as exc:
            raise HTTPException(503, unavailable) from exc
        text = result.text.strip()
        if not 200 <= len(text) <= 8000 or not all(
            h in text.lower() for h in ("worked example", "self-check", "answer")
        ):
            raise HTTPException(503, unavailable)
        if len(_guides) >= 300:
            _guides.pop(next(iter(_guides)))
        _guides[key] = text
        return text
