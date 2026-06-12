#RENDER LIVE LIK : https://nec-project3-9.onrender.com/

# AI Healthcare System

Lightweight demo combining Streamlit UI, FastAPI backend, and small ML models
to showcase hospital operations, disease/outcome predictions, and resource
analytics.

## What it includes
- Streamlit frontend serving the dashboard at `http://127.0.0.1:8501`.
- Optional FastAPI endpoints (if the API module is used) at `http://127.0.0.1:8000`.
- Synthetic hospital data, simple ML models, and utilities for exporting
	debug charts.

## Recent changes
- Synthetic patient set increased to 250 (was 120).
- `make_model_insights()` added to generate ML-driven visuals on the Analytics page.
- Decision Flow text added to the Treatment Recommendation page (external link removed).
- Deprecated `use_container_width=True` usages removed for Streamlit compatibility.

## Setup
1. Create and activate a Python 3.10+ virtual environment:

```bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell
.venv\Scripts\activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. (Optional) Persist models for faster response on repeat runs:

```bash
python scripts/persist_models.py
```

## Run the app
- Start the Streamlit UI:

```bash
python -m streamlit run app.py --server.port 8501 --server.address 127.0.0.1
```

- (Optional) Start the FastAPI backend if applicable:

```bash
uvicorn api:app --reload --port 8000
```

## Debug utilities
- Generate quick HTML debug charts (saved to project root):

```bash
python scripts/overview_debug.py
python scripts/overview_debug_verbose.py
```

Files written (when successful): `debug_beds.html`, `debug_flow.html` (or verbose variants).

## Notes & Troubleshooting
- ML models are lightweight and trained on synthetic data on each request — rendering
	the analytics page may take a few seconds.
- If visuals do not appear, check the Streamlit terminal for tracebacks and restart
	Streamlit. Use the verbose debug script to capture errors and produce HTML charts.

If you want, I can restart Streamlit, re-run the debug script, and confirm the
generated debug HTML files.
