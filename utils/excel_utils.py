"""Excel export utilities — converts extracted invoice dicts to a downloadable .xlsx."""

from io import BytesIO
from typing import Any

import pandas as pd


def invoices_to_excel(invoices: list[dict[str, Any]]) -> bytes:
    """Convert a list of invoice dicts into an Excel file with two sheets.

    Sheet 1 — Summary: one row per invoice (top-level fields).
    Sheet 2 — Line Items: all line items across all invoices.

    Returns bytes suitable for Streamlit's download_button.
    """
    summary_rows = []
    line_item_rows = []

    for inv in invoices:
        if inv.get("extraction_error"):
            summary_rows.append(
                {
                    "vendor_name": inv.get("vendor_name", "EXTRACTION FAILED"),
                    "invoice_number": "",
                    "invoice_date": "",
                    "due_date": "",
                    "currency": "",
                    "subtotal": None,
                    "tax": None,
                    "total_amount": None,
                    "error": inv.get("extraction_error", ""),
                }
            )
            continue

        summary_rows.append(
            {
                "vendor_name": inv.get("vendor_name", ""),
                "invoice_number": inv.get("invoice_number", ""),
                "invoice_date": inv.get("invoice_date", ""),
                "due_date": inv.get("due_date", ""),
                "currency": inv.get("currency", ""),
                "subtotal": inv.get("subtotal"),
                "tax": inv.get("tax"),
                "total_amount": inv.get("total_amount"),
                "confidence": inv.get("confidence", {}).get("overall"),
                "error": "",
            }
        )

        for item in inv.get("line_items", []):
            line_item_rows.append(
                {
                    "invoice_number": inv.get("invoice_number", ""),
                    "vendor_name": inv.get("vendor_name", ""),
                    "description": item.get("description", ""),
                    "quantity": item.get("quantity"),
                    "unit_price": item.get("unit_price"),
                    "total": item.get("total"),
                }
            )

    summary_df = pd.DataFrame(summary_rows)
    line_items_df = pd.DataFrame(line_item_rows)

    buf = BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        summary_df.to_excel(writer, sheet_name="Summary", index=False)
        line_items_df.to_excel(writer, sheet_name="Line Items", index=False)
    return buf.getvalue()
