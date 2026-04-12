"""PDF parsing utilities using pdfplumber."""

from io import BytesIO

import pdfplumber


def is_valid_pdf(uploaded_file: BytesIO) -> bool:
    """Check if the uploaded file is a valid, readable PDF."""
    try:
        uploaded_file.seek(0)
        with pdfplumber.open(uploaded_file) as pdf:
            return len(pdf.pages) > 0
    except Exception:
        return False
    finally:
        uploaded_file.seek(0)


def pdf_to_text(uploaded_file: BytesIO) -> str:
    """Extract raw text from all pages of a PDF.

    Returns empty string on failure — never raises.
    """
    try:
        uploaded_file.seek(0)
        with pdfplumber.open(uploaded_file) as pdf:
            pages_text = []
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    pages_text.append(text)
            return "\n\n".join(pages_text)
    except Exception:
        return ""
    finally:
        uploaded_file.seek(0)
