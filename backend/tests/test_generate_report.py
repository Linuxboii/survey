import pytest
from unittest.mock import AsyncMock, MagicMock, patch


@pytest.mark.asyncio
async def test_generate_report_returns_string():
    """Returns a non-empty string from Sonnet."""
    from backend.generate_report import generate_report

    mock_response = MagicMock()
    mock_response.content = [MagicMock(text="## Report\n- Item 1\n- Item 2")]

    with patch("backend.generate_report._get_client") as mock_client:
        mock_client.return_value.messages.create = AsyncMock(
            return_value=mock_response
        )
        result = await generate_report(
            [{"role": "user", "content": "I run a bakery"}]
        )

    assert isinstance(result, str)
    assert len(result) > 0
    assert "Report" in result


@pytest.mark.asyncio
async def test_generate_report_formats_conversation():
    """Conversation history is formatted into the prompt as a transcript."""
    from backend.generate_report import generate_report

    mock_response = MagicMock()
    mock_response.content = [MagicMock(text="report text")]

    history = [
        {"role": "assistant", "content": "What industry?"},
        {"role": "user", "content": "Bakery"},
    ]

    with patch("backend.generate_report._get_client") as mock_client:
        mock_client.return_value.messages.create = AsyncMock(
            return_value=mock_response
        )
        await generate_report(history)

    call_kwargs = mock_client.return_value.messages.create.call_args.kwargs
    prompt_text = call_kwargs["messages"][0]["content"]
    assert "Bakery" in prompt_text
    assert "What industry?" in prompt_text
