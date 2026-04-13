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
                    "file_name": inv.get("_filename", ""),
                    "vendor_name": inv.get("vendor_name", "EXTRACTION FAILED"),
                    "dealer_name": None,
                    "invoice_number": "",
                    "order_id": None,
                    "invoice_date": "",
                    "order_date": None,
                    "due_date": None,
                    "ship_mode": None,
                    "customer_name": None,
                    "postal_code": None,
                    "country": None,
                    "currency": "",
                    "subtotal": None,
                    "discount_percent": None,
                    "discount_amount": None,
                    "tax": None,
                    "shipping_cost": None,
                    "total_amount": None,
                    "balance_due": None,
                    "confidence": None,
                    "error": inv.get("extraction_error", ""),
                }
            )
            continue

        summary_rows.append(
            {
                "file_name": inv.get("_filename", ""),
                "vendor_name": inv.get("vendor_name", ""),
                "dealer_name": inv.get("dealer_name"),
                "invoice_number": inv.get("invoice_number", ""),
                "order_id": inv.get("order_id"),
                "invoice_date": inv.get("invoice_date", ""),
                "order_date": inv.get("order_date"),
                "due_date": inv.get("due_date"),
                "ship_mode": inv.get("ship_mode"),
                "customer_name": inv.get("customer_name"),
                "postal_code": inv.get("postal_code"),
                "country": inv.get("country"),
                "currency": inv.get("currency", ""),
                "subtotal": inv.get("subtotal"),
                "discount_percent": inv.get("discount_percent"),
                "discount_amount": inv.get("discount_amount"),
                "tax": inv.get("tax"),
                "shipping_cost": inv.get("shipping_cost"),
                "total_amount": inv.get("total_amount"),
                "balance_due": inv.get("balance_due"),
                "confidence": inv.get("confidence", {}).get("overall"),
                "error": "",
            }
        )

        for item in inv.get("line_items", []):
            line_item_rows.append(
                {
                    "file_name": inv.get("_filename", ""),
                    "invoice_number": inv.get("invoice_number", ""),
                    "vendor_name": inv.get("vendor_name", ""),
                    "product_id": item.get("product_id"),
                    "sub_category": item.get("sub_category"),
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
