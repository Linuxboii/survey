import pytest
from unittest.mock import MagicMock, patch


def test_send_report_calls_sendgrid():
    """Calls SendGrid with correct to/from and report content in body."""
    from backend.send_email import send_report

    mock_sg = MagicMock()
    mock_sg.client.mail.send.post.return_value.status_code = 202

    with patch("backend.send_email.SendGridAPIClient", return_value=mock_sg):
        with patch.dict("os.environ", {
            "SENDGRID_API_KEY": "test-key",
            "REPORT_EMAIL": "test@example.com",
        }):
            send_report("## Report\n- Item 1")

    assert mock_sg.client.mail.send.post.called
    call_args = mock_sg.client.mail.send.post.call_args
    mail_data = call_args.kwargs["request_body"]
    assert mail_data["personalizations"][0]["to"][0]["email"] == "test@example.com"
    assert "Item 1" in mail_data["content"][0]["value"]


def test_send_report_raises_on_non_2xx():
    """Raises RuntimeError if SendGrid returns non-2xx status."""
    from backend.send_email import send_report

    mock_sg = MagicMock()
    mock_sg.client.mail.send.post.return_value.status_code = 500

    with patch("backend.send_email.SendGridAPIClient", return_value=mock_sg):
        with patch.dict("os.environ", {
            "SENDGRID_API_KEY": "test-key",
            "REPORT_EMAIL": "test@example.com",
        }):
            with pytest.raises(RuntimeError, match="SendGrid"):
                send_report("report content")
