import pytest
import json
from httpx import AsyncClient, ASGITransport
from unittest.mock import AsyncMock, patch, MagicMock


async def async_iter(items):
    for item in items:
        yield item


@pytest.mark.asyncio
async def test_chat_streams_sse():
    """POST /chat returns SSE stream with content chunks."""
    from backend.main import app

    sse_chunks = [
        'data: {"content": "Hello!", "done": false}\n\n',
        'data: {"content": "", "done": true, "conversation_complete": false}\n\n',
    ]

    with patch("backend.main.stream_response", return_value=async_iter(sse_chunks)):
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            response = await client.post(
                "/chat",
                json={
                    "session_id": "test-session",
                    "history": [],
                    "message": "hello",
                },
            )

    assert response.status_code == 200
    assert "text/event-stream" in response.headers["content-type"]
    assert "Hello!" in response.text


@pytest.mark.asyncio
async def test_complete_sends_email_and_returns_status():
    """POST /complete generates report, emails it, returns report_sent."""
    from backend.main import app

    with patch("backend.main.generate_report", new=AsyncMock(return_value="## Report")):
        with patch("backend.main.send_report") as mock_email:
            async with AsyncClient(
                transport=ASGITransport(app=app), base_url="http://test"
            ) as client:
                response = await client.post(
                    "/complete",
                    json={
                        "session_id": "test-session",
                        "history": [{"role": "user", "content": "I run a bakery"}],
                    },
                )

    assert response.status_code == 200
    assert response.json() == {"status": "report_sent"}
    mock_email.assert_called_once_with("## Report")


@pytest.mark.asyncio
async def test_chat_rejects_empty_message():
    """POST /chat with empty message returns 422."""
    from backend.main import app

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.post(
            "/chat",
            json={"session_id": "x", "history": [], "message": ""},
        )

    assert response.status_code == 422
