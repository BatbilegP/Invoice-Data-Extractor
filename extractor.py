"""Core AI extraction logic — sends PDF text to Claude and returns structured data."""

import json
import os

import anthropic

MODEL = "claude-sonnet-4-20250514"

EXTRACTION_PROMPT = """Extract structured invoice data from the text below.
Return ONLY valid JSON — no explanation, no markdown fences, no preamble.

Required JSON schema:
{
    "vendor_name": string,
    "dealer_name": string or null,
    "invoice_number": string,
    "order_id": string or null,
    "invoice_date": string (YYYY-MM-DD) or null,
    "order_date": string (YYYY-MM-DD) or null,
    "due_date": string (YYYY-MM-DD) or null,
    "ship_mode": string or null,
    "customer_name": string or null,
    "postal_code": string or null,
    "country": string or null,
    "currency": string (e.g. "USD", "EUR", "MNT"),
    "subtotal": number or null,
    "discount_percent": number or null,
    "discount_amount": number or null,
    "tax": number or null,
    "shipping_cost": number or null,
    "total_amount": number or null,
    "balance_due": number or null,
    "line_items": [
        {
            "product_id": string or null,
            "sub_category": string or null,
            "description": string,
            "quantity": number or null,
            "unit_price": number or null,
            "total": number or null
        }
    ],
    "confidence": {
        "vendor_name": float (0.0 to 1.0),
        "invoice_number": float,
        "invoice_date": float,
        "total_amount": float,
        "line_items": float,
        "overall": float
    }
}

Rules:
- The invoice may be in ANY language (Mongolian, Chinese, Japanese, Korean, Russian, etc.).
- Always return field NAMES in English exactly as shown in the schema above.
- Return field VALUES in their original language (e.g. vendor name in Cyrillic, descriptions in Japanese).
- Dates and numbers must always use the standard formats specified above regardless of language.
- If a field is missing from the invoice, use null.
- Dates must be YYYY-MM-DD format. If only month/year, use the 1st of the month.
- Currency should be a 3-letter ISO code, even if the invoice uses local currency symbols.
- All monetary amounts should be numbers (no currency symbols).
- line_items should contain every line item found. If none, use an empty list.
- dealer_name is the seller/supplier name if different from vendor_name.
- ship_mode is the shipping method (e.g. "First Class", "Standard", "Express").
- balance_due is the remaining amount owed (may differ from total if partial payment made).
- discount_percent is the percentage (e.g. 10 for 10%), discount_amount is the monetary value.
- For each field in "confidence", rate how certain you are from 0.0 (guessing) to 1.0 (certain).
- "overall" is the average confidence across all fields.

Invoice text:
"""


_CONFIDENCE_FIELDS = ["vendor_name", "invoice_number", "invoice_date",
                      "total_amount", "line_items", "overall"]


def _validate_confidence(data: dict) -> dict:
    """Ensure confidence dict exists with valid floats; fill defaults if missing."""
    conf = data.get("confidence")
    if not isinstance(conf, dict):
        conf = {}
    for field in _CONFIDENCE_FIELDS:
        val = conf.get(field)
        if not isinstance(val, (int, float)) or not (0.0 <= val <= 1.0):
            conf[field] = 0.5
    data["confidence"] = conf
    return data


def _sanitize_json(raw: str) -> str:
    """Strip any text before the first { and after the last }."""
    start = raw.find("{")
    end = raw.rfind("}")
    if start == -1 or end == -1:
        return raw
    return raw[start : end + 1]


def extract_invoice_data(pdf_text: str) -> dict:
    """Send PDF text to Claude API and return a structured invoice dict.

    Returns a dict with extraction_error key set on failure.
    """
    if not pdf_text or not pdf_text.strip():
        return {
            "extraction_error": "No text could be extracted from this PDF. "
            "It may be a scanned image — OCR is not yet supported."
        }

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return {"extraction_error": "ANTHROPIC_API_KEY not set."}

    client = anthropic.Anthropic(api_key=api_key)

    try:
        message = client.messages.create(
            model=MODEL,
            max_tokens=2048,
            messages=[
                {
                    "role": "user",
                    "content": EXTRACTION_PROMPT + pdf_text,
                }
            ],
        )
        raw_response = message.content[0].text
    except anthropic.APIError as e:
        return {"extraction_error": f"Claude API error: {e}"}

    try:
        cleaned = _sanitize_json(raw_response)
        data = json.loads(cleaned)
    except (json.JSONDecodeError, ValueError) as e:
        return {
            "extraction_error": f"Failed to parse Claude response as JSON: {e}",
            "raw_response": raw_response,
        }

    data = _validate_confidence(data)
    data["raw_text"] = pdf_text
    data["extraction_error"] = None
    return data


IMAGE_EXTRACTION_PROMPT = """Extract structured invoice data from this invoice image.
Return ONLY valid JSON — no explanation, no markdown fences, no preamble.

Required JSON schema:
{
    "vendor_name": string,
    "dealer_name": string or null,
    "invoice_number": string,
    "order_id": string or null,
    "invoice_date": string (YYYY-MM-DD) or null,
    "order_date": string (YYYY-MM-DD) or null,
    "due_date": string (YYYY-MM-DD) or null,
    "ship_mode": string or null,
    "customer_name": string or null,
    "postal_code": string or null,
    "country": string or null,
    "currency": string (e.g. "USD", "EUR", "MNT"),
    "subtotal": number or null,
    "discount_percent": number or null,
    "discount_amount": number or null,
    "tax": number or null,
    "shipping_cost": number or null,
    "total_amount": number or null,
    "balance_due": number or null,
    "line_items": [
        {
            "product_id": string or null,
            "sub_category": string or null,
            "description": string,
            "quantity": number or null,
            "unit_price": number or null,
            "total": number or null
        }
    ],
    "confidence": {
        "vendor_name": float (0.0 to 1.0),
        "invoice_number": float,
        "invoice_date": float,
        "total_amount": float,
        "line_items": float,
        "overall": float
    }
}

Rules:
- The invoice may be in ANY language (Mongolian, Chinese, Japanese, Korean, Russian, etc.).
- Always return field NAMES in English exactly as shown in the schema above.
- Return field VALUES in their original language (e.g. vendor name in Cyrillic, descriptions in Japanese).
- Dates and numbers must always use the standard formats specified above regardless of language.
- If a field is missing from the invoice, use null.
- Dates must be YYYY-MM-DD format. If only month/year, use the 1st of the month.
- Currency should be a 3-letter ISO code, even if the invoice uses local currency symbols.
- All monetary amounts should be numbers (no currency symbols).
- line_items should contain every line item found. If none, use an empty list.
- dealer_name is the seller/supplier name if different from vendor_name.
- ship_mode is the shipping method (e.g. "First Class", "Standard", "Express").
- balance_due is the remaining amount owed (may differ from total if partial payment made).
- discount_percent is the percentage (e.g. 10 for 10%), discount_amount is the monetary value.
- For each field in "confidence", rate how certain you are from 0.0 (guessing) to 1.0 (certain).
- "overall" is the average confidence across all fields.
"""


def extract_invoice_from_image(image_base64: str, mime_type: str) -> dict:
    """Send an invoice image to Claude vision API and return structured data.

    Returns a dict with extraction_error key set on failure.
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return {"extraction_error": "ANTHROPIC_API_KEY not set."}

    client = anthropic.Anthropic(api_key=api_key)

    try:
        message = client.messages.create(
            model=MODEL,
            max_tokens=2048,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": mime_type,
                                "data": image_base64,
                            },
                        },
                        {
                            "type": "text",
                            "text": IMAGE_EXTRACTION_PROMPT,
                        },
                    ],
                }
            ],
        )
        raw_response = message.content[0].text
    except anthropic.APIError as e:
        return {"extraction_error": f"Claude API error: {e}"}

    try:
        cleaned = _sanitize_json(raw_response)
        data = json.loads(cleaned)
    except (json.JSONDecodeError, ValueError) as e:
        return {
            "extraction_error": f"Failed to parse Claude response as JSON: {e}",
            "raw_response": raw_response,
        }

    data = _validate_confidence(data)
    data["extraction_error"] = None
    return data
