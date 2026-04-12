"""Invoice Data Extractor — Streamlit UI entrypoint."""

import streamlit as st
from dotenv import load_dotenv

from extractor import extract_invoice_data
from utils.auth import increment_usage, validate_license
from utils.excel_utils import invoices_to_excel
from utils.pdf_utils import is_valid_pdf, pdf_to_text

load_dotenv()

st.set_page_config(page_title="Invoice Data Extractor", page_icon="📄", layout="wide")

st.title("📄 Invoice Data Extractor")
st.caption("Upload PDF invoices → get structured data in Excel.")

# ── Free-trial usage tracking via session state ───────────────────────────────

FREE_LIMIT = 3  # free extractions before requiring a license

if "free_usage" not in st.session_state:
    st.session_state.free_usage = 0

# ── Sidebar: License key ──────────────────────────────────────────────────────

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
    remaining_free = FREE_LIMIT - st.session_state.free_usage
    st.sidebar.info(
        f"Free trial: **{remaining_free}/{FREE_LIMIT}** extractions remaining. "
        f"Enter a license key for more."
    )

# ── Main: File uploader ──────────────────────────────────────────────────────

uploaded_files = st.file_uploader(
    "Upload PDF invoices",
    type=["pdf"],
    accept_multiple_files=True,
)

if uploaded_files and st.button("Extract Data", type="primary"):
    # ── Check usage limits ────────────────────────────────────────────────
    num_files = len(uploaded_files)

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

    # ── Extract ───────────────────────────────────────────────────────────
    results: list[dict] = []
    progress = st.progress(0, text="Extracting invoices...")

    for i, pdf_file in enumerate(uploaded_files):
        progress.progress(
            (i + 1) / num_files,
            text=f"Processing {pdf_file.name} ({i + 1}/{num_files})...",
        )

        if not is_valid_pdf(pdf_file):
            results.append(
                {"extraction_error": f"{pdf_file.name}: not a valid PDF."}
            )
            continue

        text = pdf_to_text(pdf_file)
        invoice = extract_invoice_data(text)
        invoice["_filename"] = pdf_file.name
        results.append(invoice)

        # Increment usage
        if license_info:
            increment_usage(license_key)
        else:
            st.session_state.free_usage += 1

    progress.empty()

    # ── Results ───────────────────────────────────────────────────────────
    successes = [r for r in results if not r.get("extraction_error")]
    failures = [r for r in results if r.get("extraction_error")]

    if successes:
        st.success(f"Successfully extracted {len(successes)} invoice(s).")

        # Preview table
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
                }
            )
        st.dataframe(preview_data, use_container_width=True)

        # Download button
        excel_bytes = invoices_to_excel(successes)
        st.download_button(
            label="⬇️ Download Excel",
            data=excel_bytes,
            file_name="extracted_invoices.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

    if failures:
        st.warning(f"{len(failures)} invoice(s) failed extraction:")
        for f in failures:
            st.error(f.get("extraction_error", "Unknown error"))
