"""Hardcoded sample invoice for the live demo — no API call needed."""

SAMPLE_INVOICE: dict = {
    "vendor_name": "Acme Office Supplies LLC",
    "invoice_number": "INV-2026-0042",
    "invoice_date": "2026-03-15",
    "due_date": "2026-04-14",
    "currency": "USD",
    "subtotal": 485.00,
    "tax": 38.80,
    "total_amount": 523.80,
    "line_items": [
        {
            "description": "A4 Copy Paper (10 reams)",
            "quantity": 10,
            "unit_price": 12.50,
            "total": 125.00,
        },
        {
            "description": "Black Ink Cartridge HP 61XL",
            "quantity": 4,
            "unit_price": 35.00,
            "total": 140.00,
        },
        {
            "description": "Ergonomic Desk Lamp LED",
            "quantity": 2,
            "unit_price": 65.00,
            "total": 130.00,
        },
        {
            "description": "Whiteboard Markers (pack of 12)",
            "quantity": 3,
            "unit_price": 18.00,
            "total": 54.00,
        },
        {
            "description": "Sticky Notes 3x3 (pack of 6)",
            "quantity": 6,
            "unit_price": 6.00,
            "total": 36.00,
        },
    ],
    "confidence": {
        "vendor_name": 0.98,
        "invoice_number": 0.99,
        "invoice_date": 0.97,
        "total_amount": 0.99,
        "line_items": 0.95,
        "overall": 0.97,
    },
    "_filename": "sample_invoice.pdf",
    "extraction_error": None,
}
