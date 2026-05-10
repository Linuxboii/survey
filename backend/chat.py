import os
import json
import anthropic
from typing import AsyncIterator
from backend.prompts import SYSTEM_PROMPT

_anthropic_client = None


def _get_client() -> anthropic.AsyncAnthropic:
    global _anthropic_client
    if _anthropic_client is None:
        _anthropic_client = anthropic.AsyncAnthropic(
            api_key=os.getenv("ANTHROPIC_API_KEY")
        )
    return _anthropic_client


async def stream_response(
    history: list[dict], user_message: str
) -> AsyncIterator[str]:
    """Calls Haiku with full conversation history + new user message.
    Yields SSE-formatted strings. Strips [CONVERSATION_COMPLETE] token and
    sets conversation_complete=True in the final done event."""
    messages = history + [{"role": "user", "content": user_message}]

    # Count real answers (exclude __START__). When 10 answers received, this is the closing response.
    answer_count = sum(
        1 for m in messages
        if m["role"] == "user" and m["content"] != "__START__"
    )
    conversation_complete = answer_count >= 10

    async with _get_client().messages.stream(
        model="claude-haiku-4-5-20251001",
        max_tokens=600,
        system=SYSTEM_PROMPT,
        messages=messages,
    ) as stream:
        async for chunk in stream.text_stream:
            yield f"data: {json.dumps({'content': chunk, 'done': False})}\n\n"

    yield f"data: {json.dumps({'content': '', 'done': True, 'conversation_complete': conversation_complete})}\n\n"
