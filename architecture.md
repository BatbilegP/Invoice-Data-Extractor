# Architecture — Invoice Data Extractor

## Overview

A single-page Streamlit web app where users upload PDF invoices,
Claude AI extracts structured data, and users download a clean Excel file.
Monetized via Lemon Squeezy license keys with usage limits per plan.

---

## System Diagram

```
User Browser
     │
     ▼
┌─────────────────────────────────┐
│         Streamlit App           │
│           (app.py)              │
│                                 │
│  1. Upload PDF(s)               │
│  2. Validate license key        │
│  3. Show extraction preview     │
│  4. Download Excel button       │
└────────────┬────────────────────┘
             │
      ┌──────┴──────┐
      │             │
      ▼             ▼
┌──────────┐  ┌────────────────┐
│pdfplumber│  │  Lemon Squeezy │
│(pdf→text)│  │  License API   │
└────┬─────┘  └────────────────┘
     │
     ▼
┌─────────────────┐
│  Claude API     │
│  (text→JSON)    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  pandas +       │
│  openpyxl       │
│  (JSON→Excel)   │
└────────┬────────┘
         │
         ▼
    Excel Download
```

---

## Module Breakdown

### `app.py` — Streamlit UI
- File uploader (multi-PDF)
- License key input + validation
- Usage counter display (e.g. "12/50 documents used")
- Extraction progress spinner
- Preview table of extracted data
- Download Excel button

### `extractor.py` — Core AI Logic
```python
extract_invoice_data(pdf_text: str) -> dict
```
- Sends text to Claude API with structured JSON prompt
- Validates and parses the returned JSON
- Returns normalized invoice dict or error dict

### `utils/pdf_utils.py` — PDF Handling
```python
pdf_to_text(uploaded_file) -> str
is_valid_pdf(uploaded_file) -> bool
```
- Uses pdfplumber to extract raw text
- Handles multi-page PDFs
- Returns empty string on failure (never crashes)

### `utils/excel_utils.py` — Export
```python
invoices_to_excel(invoices: list[dict]) -> bytes
```
- Sheet 1: Summary (one row per invoice)
- Sheet 2: Line Items (all line items across invoices)
- Returns BytesIO for Streamlit download button

### `utils/auth.py` — Lemon Squeezy Gating
```python
validate_license(key: str) -> dict   # {valid, plan, usage, limit}
increment_usage(key: str) -> bool
```
- Calls Lemon Squeezy License API
- Checks usage against plan limits
- Blocks extraction if over limit

---

## Data Model

### Extracted Invoice (dict)
```python
{
    "vendor_name": str,
    "invoice_number": str,
    "invoice_date": str,       # YYYY-MM-DD
    "due_date": str,           # YYYY-MM-DD
    "currency": str,           # USD, EUR, etc.
    "subtotal": float,
    "tax": float,
    "total_amount": float,
    "line_items": [
        {
            "description": str,
            "quantity": float,
            "unit_price": float,
            "total": float
        }
    ],
    "raw_text": str,           # original PDF text (for debugging)
    "extraction_error": str    # null if successful
}
```

---

## Pricing & Usage Limits

| Plan     | Price   | Monthly Docs | Lemon Squeezy Variant ID |
|----------|---------|-------------|--------------------------|
| Starter  | $19/mo  | 50          | variant_starter          |
| Pro      | $49/mo  | 300         | variant_pro              |
| Business | $99/mo  | Unlimited   | variant_business         |

Usage tracking: stored in Lemon Squeezy license metadata (no database needed).

---

## Deployment

- **Platform**: Streamlit Cloud (free)
- **Secrets**: Set via Streamlit Cloud secrets manager (not .env)
- **Domain**: Custom domain via Namecheap CNAME → streamlit.app
- **No Docker, no server, no database needed**

---

## Key Design Decisions

| Decision | Choice | Reason |
|---|---|---|
| UI framework | Streamlit | Python-only, zero HTML/CSS needed |
| No database | Lemon Squeezy metadata | Avoids hosting complexity |
| JSON extraction | Claude API | Most accurate on messy PDFs |
| Hosting | Streamlit Cloud | Free, 1-click deploy from GitHub |
| Payments | Lemon Squeezy | Works from Mongolia, no Stripe needed |
