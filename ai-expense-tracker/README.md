# AI Expense Tracker

An interactive **AI-powered Expense Tracker** built with Python, Streamlit, Plotly, and the Google Gemini API. Log expenses in plain English, let AI auto-categorize them, and explore your spending through a clean, light-mode BI dashboard with Ocean Blue & Magenta visual themes.

## Features

- **AI Quick Add:** Type expenses naturally (e.g., `Swiggy biryani 320` or `paid 180 for Uber auto`) and automatically extract the item, amount, and category using Gemini AI (with a built-in keyword fallback).
- **Interactive BI Dashboard:**
  - 4 KPI cards (`Total Spent`, `Transactions`, `Avg / Expense`, `Top Category`).
  - **2×2 Plotly Visualization Grid** with monochromatic Ocean Blue & Magenta shade palettes and scroll-zoom locked for smooth browsing.
  - **Category Slicer** to filter all KPIs, charts, and the transaction ledger in real time.
- **Manual Expense Entry:** Expandable `+ Add expense` form for direct entry.
- **Local JSON Storage:** All expenses persist locally in `expenses.json` (`date`, `item`, `category`, `amount`).

## Tech Stack

- **Python**
- **Streamlit** (Web UI)
- **Plotly & Pandas** (Data aggregation & interactive charts)
- **Google Gemini API** (`google-genai` & `python-dotenv`)
- **JSON** (File-based persistence)

## Project Structure

```text
ai-expense-tracker/
├── ui.py              # Streamlit dashboard & Plotly visualizations
├── tracker.py         # JSON load/save & total calculation helpers
├── categorizer.py     # Gemini AI parser + keyword-based fallback
├── expenses.json      # Local expense records
├── .gitignore         # Ignores venv/, .env, __pycache__/, and *.db
└── README.md