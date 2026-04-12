# Invoice Data Extractor — Claude Code Context

## Project
AI-powered tool that extracts structured data from PDF invoices and exports to Excel.
Built by a data engineer in Mongolia. Solo project. Sell via Lemon Squeezy.

## Stack
- **Language**: Python 3.11+
- **UI**: Streamlit
- **AI**: Anthropic Claude API (claude-sonnet-4-20250514)
- **PDF parsing**: pdfplumber
- **Data**: pandas, openpyxl
- **Payments**: Lemon Squeezy (webhook-based usage gating)
- **Deploy**: Streamlit Cloud (free tier)

## Key Commands
```bash
pip install -r requirements.txt   # install deps
streamlit run app.py               # run locally at localhost:8501
pytest tests/                      # run tests
```

## Project Structure
```
invoice-extractor/
├── app.py                  # Streamlit UI entrypoint
├── extractor.py            # Claude API PDF extraction logic
├── utils/
│   ├── pdf_utils.py        # pdfplumber helpers
│   ├── excel_utils.py      # openpyxl/pandas export helpers
│   └── auth.py             # Lemon Squeezy license gating
├── tests/
│   ├── test_extractor.py
│   └── sample_invoices/    # test PDF fixtures
├── tasks/
│   ├── todo.md             # current task checklist
│   └── lessons.md          # mistakes + fixes log
├── .env.example
├── requirements.txt
└── CLAUDE.md
```

## Code Style
- Python only — no JS, no HTML templates
- Type hints on all functions
- Docstrings on public functions
- Never hardcode API keys — always use os.environ
- Keep functions small and single-purpose
- Prefer returning dicts/dataclasses over raw strings

## AI Extraction Rules
- Always ask Claude to return ONLY valid JSON — no preamble
- Validate JSON before using it — wrap in try/except
- If extraction fails, return a clear error dict, never crash
- Claude model to use: claude-sonnet-4-20250514

## Environment Variables
See .env.example — never commit .env to git.

## Workflow
- Before coding anything non-trivial: write plan to tasks/todo.md first
- After any bug fix: log what went wrong in tasks/lessons.md
- Never edit on main branch — always use a feature branch
- Test with at least 2 sample PDFs before marking task done
