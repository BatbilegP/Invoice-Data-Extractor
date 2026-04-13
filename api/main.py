"""FastAPI wrapper for the Invoice Data Extractor."""

from __future__ import annotations

import sys
from io import BytesIO
from pathlib import Path

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, File, UploadFile

# Add project root to path so we can import project modules
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

load_dotenv()

from api.auth import verify_api_key
from api.models import ExtractionResult, InvoiceResponse
from extractor import extract_invoice_data, extract_invoice_from_image
from utils.auth import increment_usage
from utils.image_utils import SUPPORTED_IMAGE_TYPES, get_mime_type, image_to_base64, is_valid_image
from utils.pdf_utils import is_valid_pdf, pdf_to_text

app = FastAPI(
    title="Invoice Data Extractor API",
    version="1.0.0",
    description="Extract structured data from PDF and image invoices using AI.",
)

SUPPORTED_EXTENSIONS = {"pdf", *SUPPORTED_IMAGE_TYPES}


def _get_extension(filename: str) -> str:
    """Extract lowercase file extension from a filename."""
    return filename.rsplit(".", 1)[-1].lower() if "." in filename else ""


@app.post("/extract", response_model=ExtractionResult)
async def extract_invoices(
    files: list[UploadFile] = File(..., description="PDF or image invoice files"),
    license_info: dict = Depends(verify_api_key),
) -> ExtractionResult:
    """Extract structured invoice data from uploaded files.

    Accepts PDF, PNG, JPG, JPEG, and WEBP files.
    Returns structured JSON with invoice fields, line items, and confidence scores.
    """
    remaining = license_info["limit"] - license_info["usage"]
    if len(files) > remaining:
        return ExtractionResult(
            invoices=[],
            total_files=len(files),
            successful=0,
            failed=len(files),
        )

    invoices: list[InvoiceResponse] = []
    successful = 0
    failed = 0

    for upload in files:
        ext = _get_extension(upload.filename or "")
        if ext not in SUPPORTED_EXTENSIONS:
            invoices.append(
                InvoiceResponse(
                    extraction_error=f"{upload.filename}: unsupported format '{ext}'.",
                    filename=upload.filename,
                )
            )
            failed += 1
            continue

        content = await upload.read()
        file_buf = BytesIO(content)
        is_image = ext in SUPPORTED_IMAGE_TYPES

        if is_image:
            if not is_valid_image(file_buf):
                invoices.append(
                    InvoiceResponse(
                        extraction_error=f"{upload.filename}: not a valid image.",
                        filename=upload.filename,
                    )
                )
                failed += 1
                continue
            b64 = image_to_base64(file_buf)
            mime = get_mime_type(upload.filename or "image.png")
            result = extract_invoice_from_image(b64, mime)
        else:
            if not is_valid_pdf(file_buf):
                invoices.append(
                    InvoiceResponse(
                        extraction_error=f"{upload.filename}: not a valid PDF.",
                        filename=upload.filename,
                    )
                )
                failed += 1
                continue
            text = pdf_to_text(file_buf)
            result = extract_invoice_data(text)

        result["filename"] = upload.filename

        if result.get("extraction_error"):
            failed += 1
        else:
            successful += 1
            # Increment usage on Lemon Squeezy
            # license_info key is passed via header, extract from depends
            increment_usage(license_info.get("_key", ""))

        invoices.append(InvoiceResponse(**{
            k: v for k, v in result.items()
            if k in InvoiceResponse.model_fields
        }))

    return ExtractionResult(
        invoices=invoices,
        total_files=len(files),
        successful=successful,
        failed=failed,
    )


@app.get("/health")
async def health() -> dict:
    """Health check endpoint."""
    return {"status": "ok"}
