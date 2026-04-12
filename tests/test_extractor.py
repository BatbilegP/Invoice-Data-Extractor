"""Tests for extractor.py — validates JSON parsing and error handling."""

import json
from unittest.mock import MagicMock, patch

import pytest

from extractor import _sanitize_json, extract_invoice_data

# ── _sanitize_json tests ─────────────────────────────────────────────────────


def test_sanitize_json_clean():
    raw = '{"vendor_name": "Acme"}'
    assert _sanitize_json(raw) == raw


def test_sanitize_json_with_preamble():
    raw = 'Here is the JSON:\n{"vendor_name": "Acme"}'
    assert _sanitize_json(raw) == '{"vendor_name": "Acme"}'


def test_sanitize_json_with_trailing_text():
    raw = '{"total": 100}\nLet me know if you need more.'
    assert _sanitize_json(raw) == '{"total": 100}'


def test_sanitize_json_no_braces():
    raw = "No JSON here"
    assert _sanitize_json(raw) == raw


# ── extract_invoice_data tests ───────────────────────────────────────────────


def test_empty_text_returns_error():
    result = extract_invoice_data("")
    assert result["extraction_error"] is not None
    assert "No text" in result["extraction_error"]


def test_whitespace_only_returns_error():
    result = extract_invoice_data("   \n\n  ")
    assert result["extraction_error"] is not None


@patch.dict("os.environ", {"ANTHROPIC_API_KEY": ""})
def test_missing_api_key_returns_error():
    result = extract_invoice_data("Some invoice text")
    assert "ANTHROPIC_API_KEY" in result["extraction_error"]


MOCK_CLAUDE_RESPONSE = json.dumps(
    {
        "vendor_name": "Acme Corp",
        "invoice_number": "INV-001",
        "invoice_date": "2026-01-15",
        "due_date": "2026-02-15",
        "currency": "USD",
        "subtotal": 100.00,
        "tax": 10.00,
        "total_amount": 110.00,
        "line_items": [
            {
                "description": "Widget",
                "quantity": 10,
                "unit_price": 10.00,
                "total": 100.00,
            }
        ],
    }
)


@patch.dict("os.environ", {"ANTHROPIC_API_KEY": "test-key"})
@patch("extractor.anthropic.Anthropic")
def test_successful_extraction(mock_anthropic_cls):
    mock_client = MagicMock()
    mock_anthropic_cls.return_value = mock_client

    mock_message = MagicMock()
    mock_message.content = [MagicMock(text=MOCK_CLAUDE_RESPONSE)]
    mock_client.messages.create.return_value = mock_message

    result = extract_invoice_data("Invoice #INV-001 from Acme Corp...")

    assert result["extraction_error"] is None
    assert result["vendor_name"] == "Acme Corp"
    assert result["total_amount"] == 110.00
    assert len(result["line_items"]) == 1
    assert result["raw_text"] == "Invoice #INV-001 from Acme Corp..."


@patch.dict("os.environ", {"ANTHROPIC_API_KEY": "test-key"})
@patch("extractor.anthropic.Anthropic")
def test_invalid_json_response(mock_anthropic_cls):
    mock_client = MagicMock()
    mock_anthropic_cls.return_value = mock_client

    mock_message = MagicMock()
    mock_message.content = [MagicMock(text="This is not valid JSON at all")]
    mock_client.messages.create.return_value = mock_message

    result = extract_invoice_data("Some invoice text")

    assert result["extraction_error"] is not None
    assert "Failed to parse" in result["extraction_error"]
