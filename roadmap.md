# Roadmap — Invoice Data Extractor

## Goal
Launch a working, paid SaaS product in 7 days.
Target: first paying customer by end of Week 1.
Target revenue: $100/day within 60 days (3 Pro subscribers).

---

## Week 1 — Build & Launch

### Day 1 — Environment Setup
- [ ] Create GitHub repo `invoice-extractor`
- [ ] Set up Python 3.11 virtual environment
- [ ] Install all dependencies (`pip install -r requirements.txt`)
- [ ] Get Anthropic API key → test Claude API with a simple prompt
- [ ] Download 5 real invoice PDFs for testing (search "sample invoice PDF")
- [ ] Verify pdfplumber can extract text from sample PDFs
- **Done when**: Claude API returns a response, pdfplumber extracts text

### Day 2 — Core AI Extraction Pipeline
- [ ] Write `extractor.py` with `extract_invoice_data()` function
- [ ] Test extraction on all 5 sample PDFs
- [ ] Handle edge cases: scanned PDFs, missing fields, wrong format
- [ ] Write `tests/test_extractor.py` with at least 3 test cases
- **Done when**: 4 out of 5 sample PDFs extract correctly

### Day 3 — Excel Export
- [ ] Write `utils/pdf_utils.py`
- [ ] Write `utils/excel_utils.py` with Summary + Line Items sheets
- [ ] Test full pipeline: PDF → text → JSON → Excel
- [ ] Make sure Excel file opens correctly in LibreOffice/Excel
- **Done when**: Can upload PDF, get Excel download end-to-end

### Day 4 — Streamlit UI
- [ ] Build `app.py` with full Streamlit interface
- [ ] File uploader (multi-PDF support)
- [ ] Progress spinner during extraction
- [ ] Preview table before download
- [ ] Error messages for bad PDFs
- [ ] Download button for Excel
- **Done when**: Full UI works locally, looks clean

### Day 5 — Payments (Lemon Squeezy)
- [ ] Create Lemon Squeezy account at lemonsqueezy.com
- [ ] Create 3 products (Starter $19, Pro $49, Business $99)
- [ ] Write `utils/auth.py` with license key validation
- [ ] Add license key input to Streamlit UI
- [ ] Block extraction if over usage limit
- [ ] Test full flow: buy license → enter key → use app
- **Done when**: License gating works end-to-end

### Day 6 — Deploy
- [ ] Push code to GitHub (make repo public or private)
- [ ] Deploy on Streamlit Cloud (streamlit.io/cloud)
- [ ] Add secrets (ANTHROPIC_API_KEY, LEMONSQUEEZY_API_KEY) in Streamlit Cloud
- [ ] Buy domain on Namecheap (~$12)
- [ ] Point domain CNAME to Streamlit app
- [ ] Test on mobile + desktop
- **Done when**: Live URL works, payments work, extractions work

### Day 7 — Launch
- [ ] Write Reddit post for r/bookkeeping (see template below)
- [ ] Post on r/accounting
- [ ] Post on r/smallbusiness
- [ ] Post on LinkedIn
- [ ] DM 5 freelance accountants on Upwork/Fiverr offering free trial
- [ ] Reply to every comment within 1 hour
- **Done when**: At least 10 people tried the free extraction

---

## Reddit Launch Template

> **Title**: "I built a tool that extracts invoice data to Excel automatically — free to try, would love feedback"
>
> "I'm a data engineer and I kept seeing accountants manually copy-paste invoice data into spreadsheets.
> Built a tool where you upload PDFs and get a clean Excel file instantly.
> Tested on 50+ invoices. Free to try (no account needed for first 3 docs).
> Link: [your-domain.com]
> Would love brutal feedback from real bookkeepers."

---

## Week 2 — Improve

- [ ] Add support for image-based PDFs (OCR with pytesseract)
- [ ] Add batch processing (zip file of 50 invoices at once)
- [ ] Add CSV export option
- [ ] Fix top 3 bugs from Week 1 user feedback
- [ ] Add a simple landing page (replace Streamlit default)

---

## Week 3–4 — Grow

- [ ] Reach out to 20 accounting firms by email
- [ ] Create 3 TikTok/YouTube Shorts showing the tool in action
- [ ] Add Google Analytics to track signups
- [ ] Set up email list (MailerLite free tier)
- [ ] First goal: 5 paying customers ($245/mo)

---

## 60-Day Revenue Target

| Week | Paying Customers | Monthly Revenue |
|------|-----------------|-----------------|
| Week 1 | 0–1 | $0–49 |
| Week 2 | 1–3 | $49–147 |
| Week 3–4 | 3–7 | $147–343 |
| Month 2 | 7–20 | $343–980 |
| Month 2 end | 20–35 | $980–1,715 |

**$100/day = $3,000/month = ~35 Starter subscribers or ~10 Pro subscribers**

---

## tasks/todo.md
Use this file to track daily tasks. Claude Code will read it automatically.
Format:
```
## Today
- [ ] Task 1
- [x] Done task

## Blocked
- Waiting for X

## Notes
- Learned that pdfplumber fails on scanned images → use pytesseract
```

## tasks/lessons.md
Log every bug and fix here so Claude Code learns your project patterns.
Format:
```
## 2026-04-12
**Bug**: Claude API sometimes returns JSON with trailing comma
**Fix**: Use json5 library or strip with regex before parsing
**Rule**: Always wrap json.loads() in try/except, log raw response on failure
```
