"""Invoice Data Extractor — Streamlit UI entrypoint."""

from datetime import datetime

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from extractor import extract_invoice_data, extract_invoice_from_image
from sample_data import SAMPLE_INVOICE
from utils.auth import increment_usage, validate_license
from utils.excel_utils import invoices_to_excel
from utils.image_utils import (
    SUPPORTED_IMAGE_TYPES,
    get_mime_type,
    image_to_base64,
    is_valid_image,
)
from utils.pdf_utils import is_valid_pdf, pdf_to_text
from utils.zip_utils import extract_files_from_zip, is_valid_zip

load_dotenv()

FREE_LIMIT = 3

COLUMN_TO_KEY = {
    "Vendor": "vendor_name",
    "Dealer": "dealer_name",
    "Customer": "customer_name",
    "Invoice #": "invoice_number",
    "Order ID": "order_id",
    "Invoice Date": "invoice_date",
    "Order Date": "order_date",
    "Ship Mode": "ship_mode",
    "Currency": "currency",
    "Subtotal": "subtotal",
    "Discount %": "discount_percent",
    "Discount Amt": "discount_amount",
    "Tax": "tax",
    "Shipping": "shipping_cost",
    "Total": "total_amount",
    "Balance Due": "balance_due",
}


def _apply_edits(invoices: list[dict], edited_df: pd.DataFrame) -> list[dict]:
    """Merge user edits from the data_editor back into invoice dicts."""
    for i, row in edited_df.iterrows():
        if i >= len(invoices):
            break
        for col, key in COLUMN_TO_KEY.items():
            if col in row:
                invoices[i][key] = row[col]
    return invoices


def _format_confidence(inv: dict) -> str:
    """Format the overall confidence score for display."""
    score = inv.get("confidence", {}).get("overall", 0)
    if score >= 0.9:
        return f"High ({score:.0%})"
    if score >= 0.7:
        return f"Medium ({score:.0%})"
    return f"Low ({score:.0%})"


# ── Page config (must be first Streamlit call) ──────────────────────────────

st.set_page_config(page_title="Invoice Data Extractor", page_icon="📄", layout="wide")

# Open Graph meta tags for social sharing
st.markdown(
    """
    <meta property="og:title" content="Invoice Data Extractor — PDF to Excel in Seconds">
    <meta property="og:description" content="Upload PDF or image invoices and get structured Excel data instantly. AI-powered extraction supporting any language.">
    <meta property="og:type" content="website">
    <meta name="description" content="AI-powered invoice data extraction. Upload PDFs or images, get structured Excel output. Supports any language.">
    """,
    unsafe_allow_html=True,
)

# ── Session state init ──────────────────────────────────────────────────────

if "free_usage" not in st.session_state:
    st.session_state.free_usage = 0
if "extraction_history" not in st.session_state:
    st.session_state.extraction_history: list[dict] = []


# ── Landing page ────────────────────────────────────────────────────────────

def render_landing_page() -> None:
    """Render the marketing landing page."""
    st.title("Invoice Data Extractor")
    st.subheader("Upload invoices. Get structured Excel data. In seconds.")

    st.write("")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Formats Supported", "PDF + Images")
    with col2:
        st.metric("Languages", "Any")
    with col3:
        st.metric("Output", "Structured Excel")

    st.divider()

    # How it works
    st.header("How It Works")
    step1, step2, step3 = st.columns(3)
    with step1:
        st.subheader("1. Upload")
        st.write("Drag and drop your PDF invoices, images (PNG, JPG, WEBP), or a ZIP file with multiple invoices.")
    with step2:
        st.subheader("2. Extract")
        st.write("AI reads every field — vendor, dates, amounts, line items — in any language. Edit results inline before downloading.")
    with step3:
        st.subheader("3. Download")
        st.write("Get a clean Excel file with a Summary sheet and a Line Items sheet. Ready for your accounting software.")

    st.divider()

    # Live demo preview
    st.header("See It in Action")
    demo_inv = SAMPLE_INVOICE
    st.dataframe(
        [
            {
                "Vendor": demo_inv["vendor_name"],
                "Invoice #": demo_inv["invoice_number"],
                "Date": demo_inv["invoice_date"],
                "Total": demo_inv["total_amount"],
                "Currency": demo_inv["currency"],
                "Confidence": _format_confidence(demo_inv),
            }
        ],
        use_container_width=True,
    )
    demo_excel = invoices_to_excel([demo_inv])
    st.download_button(
        label="Download Sample Excel",
        data=demo_excel,
        file_name="sample_invoice.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        key="landing_demo_download",
    )

    st.divider()

    # Pricing
    st.header("Pricing")
    free_col, starter_col, pro_col, biz_col = st.columns(4)
    with free_col:
        st.subheader("Free Trial")
        st.write("**$0**")
        st.write("3 documents")
        st.write("No account needed")
    with starter_col:
        st.subheader("Starter")
        st.write("**$19/mo**")
        st.write("50 documents/month")
        st.write("All formats + ZIP")
    with pro_col:
        st.subheader("Pro")
        st.write("**$49/mo**")
        st.write("300 documents/month")
        st.write("Priority support")
    with biz_col:
        st.subheader("Business")
        st.write("**$99/mo**")
        st.write("Unlimited documents")
        st.write("API access")

    st.write("")

    # CTA
    if st.button("Start Extracting — Free", type="primary", use_container_width=True):
        st.query_params["page"] = "app"
        st.rerun()


# ── Extraction tool ─────────────────────────────────────────────────────────

def render_extraction_tool() -> None:
    """Render the main extraction tool UI."""
    st.title("📄 Invoice Data Extractor")
    st.caption("Upload PDF or image invoices → get structured data in Excel.")

    # Back to landing page
    if st.button("< Back to home"):
        st.query_params.clear()
        st.rerun()

    # ── Demo mode ────────────────────────────────────────────────────────
    with st.expander("Try a demo — no upload needed", expanded=False):
        st.info("This is sample data to show how the tool works. Upload your own invoices below.")
        demo_inv = SAMPLE_INVOICE
        st.dataframe(
            [
                {
                    "File": demo_inv["_filename"],
                    "Vendor": demo_inv["vendor_name"],
                    "Invoice #": demo_inv["invoice_number"],
                    "Date": demo_inv["invoice_date"],
                    "Total": demo_inv["total_amount"],
                    "Currency": demo_inv["currency"],
                    "Confidence": _format_confidence(demo_inv),
                }
            ],
            use_container_width=True,
        )
        demo_excel = invoices_to_excel([demo_inv])
        st.download_button(
            label="Download Sample Excel",
            data=demo_excel,
            file_name="sample_invoice.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="demo_download",
        )

    # ── Sidebar: License key ─────────────────────────────────────────────
    st.sidebar.header("License")
    license_key = st.sidebar.text_input(
        "Lemon Squeezy license key", type="password", help="Leave blank for free trial."
    )

    license_info: dict | None = None
    if license_key:
        license_info = validate_license(license_key)
        if license_info["valid"]:
            st.sidebar.success(
                f"Plan: **{license_info['plan'].title()}** — "
                f"{license_info['usage']}/{license_info['limit']} docs used"
            )
        else:
            st.sidebar.error(license_info.get("error", "Invalid license key."))
            license_info = None
    else:
        st.sidebar.info(f"Free trial: up to {FREE_LIMIT} documents, no key needed.")

    # ── Sidebar: Extraction history ──────────────────────────────────────
    if st.session_state.get("extraction_history"):
        st.sidebar.divider()
        st.sidebar.header("History")
        for i, entry in enumerate(reversed(st.session_state.extraction_history)):
            label = f"{entry['timestamp']} — {len(entry['filenames'])} file(s)"
            st.sidebar.download_button(
                label=label,
                data=entry["excel_bytes"],
                file_name=f"invoices_{entry['timestamp'].replace(':', '')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key=f"history_{i}",
            )

    # ── Main: File uploader ──────────────────────────────────────────────
    uploaded_files = st.file_uploader(
        "Upload invoices (PDF, images, or ZIP)",
        type=["pdf", *SUPPORTED_IMAGE_TYPES, "zip"],
        accept_multiple_files=True,
    )

    if uploaded_files and st.button("Extract Data", type="primary"):
        # ── Expand ZIP files ─────────────────────────────────────────────
        expanded_files: list = []
        for f in uploaded_files:
            if f.name.lower().endswith(".zip"):
                if not is_valid_zip(f):
                    st.error(f"{f.name}: not a valid ZIP file.")
                    continue
                zip_files, zip_err = extract_files_from_zip(f)
                if zip_err:
                    st.warning(zip_err)
                expanded_files.extend(zip_files)
            else:
                expanded_files.append(f)

        if not expanded_files:
            st.error("No supported files found.")
            st.stop()

        num_files = len(expanded_files)

        # ── Check usage limits ───────────────────────────────────────────
        if license_info:
            remaining = license_info["limit"] - license_info["usage"]
            if num_files > remaining:
                st.error(
                    f"You have {remaining} extractions left on your plan, "
                    f"but uploaded {num_files} files."
                )
                st.stop()
        else:
            remaining_free = FREE_LIMIT - st.session_state.free_usage
            if num_files > remaining_free:
                st.error(
                    f"Free trial: {remaining_free} extractions remaining. "
                    f"Enter a license key for more."
                )
                st.stop()

        # ── Extract ──────────────────────────────────────────────────────
        results: list[dict] = []
        progress = st.progress(0, text="Extracting invoices...")

        for i, uploaded_file in enumerate(expanded_files):
            progress.progress(
                (i + 1) / num_files,
                text=f"Processing {uploaded_file.name} ({i + 1}/{num_files})...",
            )

            ext = uploaded_file.name.rsplit(".", 1)[-1].lower() if "." in uploaded_file.name else ""
            is_image = ext in SUPPORTED_IMAGE_TYPES

            if is_image:
                if not is_valid_image(uploaded_file):
                    results.append(
                        {"extraction_error": f"{uploaded_file.name}: not a valid image."}
                    )
                    continue
                base64_data = image_to_base64(uploaded_file)
                mime = get_mime_type(uploaded_file.name)
                invoice = extract_invoice_from_image(base64_data, mime)
            else:
                if not is_valid_pdf(uploaded_file):
                    results.append(
                        {"extraction_error": f"{uploaded_file.name}: not a valid PDF."}
                    )
                    continue
                text = pdf_to_text(uploaded_file)
                invoice = extract_invoice_data(text)

            invoice["_filename"] = uploaded_file.name
            results.append(invoice)

            # Increment usage
            if license_info:
                increment_usage(license_key)
            else:
                st.session_state.free_usage += 1

        progress.empty()

        # ── Results ──────────────────────────────────────────────────────
        successes = [r for r in results if not r.get("extraction_error")]
        failures = [r for r in results if r.get("extraction_error")]

        if successes:
            st.success(f"Successfully extracted {len(successes)} invoice(s).")

            # Editable preview table
            preview_data = []
            for inv in successes:
                preview_data.append(
                    {
                        "File": inv.get("_filename", ""),
                        "Vendor": inv.get("vendor_name", ""),
                        "Dealer": inv.get("dealer_name", ""),
                        "Customer": inv.get("customer_name", ""),
                        "Invoice #": inv.get("invoice_number", ""),
                        "Order ID": inv.get("order_id", ""),
                        "Invoice Date": inv.get("invoice_date", ""),
                        "Order Date": inv.get("order_date", ""),
                        "Ship Mode": inv.get("ship_mode", ""),
                        "Currency": inv.get("currency", ""),
                        "Subtotal": inv.get("subtotal", ""),
                        "Discount %": inv.get("discount_percent", ""),
                        "Discount Amt": inv.get("discount_amount", ""),
                        "Tax": inv.get("tax", ""),
                        "Shipping": inv.get("shipping_cost", ""),
                        "Total": inv.get("total_amount", ""),
                        "Balance Due": inv.get("balance_due", ""),
                        "Confidence": _format_confidence(inv),
                    }
                )
            preview_df = pd.DataFrame(preview_data)
            edited_df = st.data_editor(
                preview_df,
                use_container_width=True,
                num_rows="fixed",
                disabled=["File", "Confidence"],
                key="invoice_editor",
            )
            successes = _apply_edits(successes, edited_df)

            # Download button
            excel_bytes = invoices_to_excel(successes)
            st.download_button(
                label="Download Excel",
                data=excel_bytes,
                file_name="extracted_invoices.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )

            # Save to history
            st.session_state.extraction_history.append(
                {
                    "timestamp": datetime.now().strftime("%H:%M:%S"),
                    "filenames": [r.get("_filename", "") for r in successes],
                    "results": successes,
                    "excel_bytes": excel_bytes,
                }
            )
            if len(st.session_state.extraction_history) > 10:
                st.session_state.extraction_history.pop(0)

        if failures:
            st.warning(f"{len(failures)} invoice(s) failed extraction:")
            for f in failures:
                st.error(f.get("extraction_error", "Unknown error"))


# ── Router ──────────────────────────────────────────────────────────────────

page = st.query_params.get("page", "home")

if page == "app":
    render_extraction_tool()
else:
    render_landing_page()
