"""Pydantic request/response models for the Invoice Extractor API."""

from __future__ import annotations

from pydantic import BaseModel


class LineItem(BaseModel):
    description: str | None = None
    quantity: float | None = None
    unit_price: float | None = None
    total: float | None = None


class Confidence(BaseModel):
    vendor_name: float = 0.5
    invoice_number: float = 0.5
    invoice_date: float = 0.5
    total_amount: float = 0.5
    line_items: float = 0.5
    overall: float = 0.5


class InvoiceResponse(BaseModel):
    vendor_name: str | None = None
    invoice_number: str | None = None
    invoice_date: str | None = None
    due_date: str | None = None
    currency: str | None = None
    subtotal: float | None = None
    tax: float | None = None
    total_amount: float | None = None
    line_items: list[LineItem] = []
    confidence: Confidence | None = None
    extraction_error: str | None = None
    filename: str | None = None


class ExtractionResult(BaseModel):
    invoices: list[InvoiceResponse]
    total_files: int
    successful: int
    failed: int
