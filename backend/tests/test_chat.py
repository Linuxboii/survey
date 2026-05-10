# pyrefly: ignore [missing-import]
import pytest
import json
from unittest.mock import AsyncMock, MagicMock, patch


async def async_iter(items):
    for item in items:
        yield item


async def collect_sse(gen):
    events = []
    async for line in gen:
        if line.startswith("data: "):
            events.append(json.loads(line[6:]))
    return events


def make_mock_stream(text_chunks):
    mock = MagicMock()
    mock.__aenter__ = AsyncMock(return_value=mock)
    mock.__aexit__ = AsyncMock(return_value=None)
    mock.text_stream = async_iter(text_chunks)
    return mock


@pytest.mark.asyncio
async def test_stream_response_yields_chunks():
    """Normal response: each chunk forwarded, final event has done=True."""
    from backend.chat import stream_response

    mock_stream = make_mock_stream(["Hello ", "there!"])

    with patch("backend.chat._get_client") as mock_client:
        mock_client.return_value.messages.stream.return_value = mock_stream
        events = await collect_sse(stream_response([], "hi"))

    content = "".join(e["content"] for e in events if not e["done"])
    assert content == "Hello there!"
    assert events[-1] == {"content": "", "done": True, "conversation_complete": False}


@pytest.mark.asyncio
async def test_stream_response_detects_completion_token():
    """[CONVERSATION_COMPLETE] at end: stripped from content, flag set True."""
    from backend.chat import stream_response

    mock_stream = make_mock_stream(["Thanks! [CONVERSATION_COMPLETE]"])

    with patch("backend.chat._get_client") as mock_client:
        mock_client.return_value.messages.stream.return_value = mock_stream
        events = await collect_sse(stream_response([], "ok"))

    all_content = "".join(e["content"] for e in events if not e["done"])
    assert "[CONVERSATION_COMPLETE]" not in all_content
    assert "Thanks!" in all_content
    assert events[-1]["conversation_complete"] is True


@pytest.mark.asyncio
async def test_stream_response_appends_user_message_to_history():
    """User message is appended to history when calling the API."""
    from backend.chat import stream_response

    mock_stream = make_mock_stream(["ok"])
    history = [{"role": "assistant", "content": "Hello!"}]

    with patch("backend.chat._get_client") as mock_client:
        mock_client.return_value.messages.stream.return_value = mock_stream
        await collect_sse(stream_response(history, "my message"))

    call_kwargs = mock_client.return_value.messages.stream.call_args.kwargs
    messages = call_kwargs["messages"]
    assert messages[-1] == {"role": "user", "content": "my message"}
    assert messages[0] == {"role": "assistant", "content": "Hello!"}
