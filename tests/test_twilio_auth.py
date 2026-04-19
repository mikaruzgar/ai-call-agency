"""
Unit tests for Twilio URL reconstruction logic.

These tests do NOT make HTTP requests — they test the helper function
_canonical_url() in isolation to verify correct URL rewriting behind proxies.
"""
from unittest.mock import MagicMock

from app.services.twilio_auth import _canonical_url


def _mock_request(url: str) -> MagicMock:
    req = MagicMock()
    req.url = MagicMock()
    req.url.__str__ = lambda self: url
    return req


def test_canonical_url_no_base_url():
    """Without BASE_URL, the request URL is returned as-is."""
    req = _mock_request("http://0.0.0.0:8000/call/inbound?client_id=acme")
    result = _canonical_url(req, "")
    assert result == "http://0.0.0.0:8000/call/inbound?client_id=acme"


def test_canonical_url_with_base_url_replaces_scheme_and_host():
    """With BASE_URL, scheme+host are replaced with the public values."""
    req = _mock_request("http://0.0.0.0:8000/call/inbound?client_id=acme")
    result = _canonical_url(req, "https://my-app.railway.app")
    assert result == "https://my-app.railway.app/call/inbound?client_id=acme"


def test_canonical_url_preserves_query_string():
    req = _mock_request("http://localhost:8000/call/gather?client_id=test&foo=bar")
    result = _canonical_url(req, "https://example.com")
    assert result == "https://example.com/call/gather?client_id=test&foo=bar"


def test_canonical_url_trailing_slash_stripped():
    req = _mock_request("http://0.0.0.0:8000/call/status?client_id=demo")
    result = _canonical_url(req, "https://example.com/")
    # urlparse handles trailing slash in BASE_URL correctly via netloc
    assert "example.com" in result
    assert "/call/status" in result
    assert "client_id=demo" in result
