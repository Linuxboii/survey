import os
import anthropic
from backend.prompts import REPORT_PROMPT

_anthropic_client = None


def _get_client() -> anthropic.AsyncAnthropic:
    global _anthropic_client
    if _anthropic_client is None:
        _anthropic_client = anthropic.AsyncAnthropic(
            api_key=os.getenv("ANTHROPIC_API_KEY")
        )
    return _anthropic_client


def _format_conversation(history: list[dict]) -> str:
    lines = []
    for msg in history:
        role = "Business Owner" if msg["role"] == "user" else "Interviewer"
        lines.append(f"{role}: {msg['content']}")
    return "\n\n".join(lines)


async def generate_report(history: list[dict], name: str = "", phone: str = "") -> str:
    """Calls Haiku with the full conversation to generate a markdown report."""
    conversation = _format_conversation(history)
    prompt = REPORT_PROMPT.format(conversation=conversation, name=name, phone=phone)

    response = await _get_client().messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text
