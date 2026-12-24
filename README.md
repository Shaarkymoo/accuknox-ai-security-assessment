# AccuKnox — AI Security Engineer Assessment

Submission by **Shaarav Agarwal** for the AI Security Engineer Trainee technical round.

## Contents

- [`Shaarav_Agarwal.docx`](./Shaarav_Agarwal.docx) — Full written submission (also readable directly in Markdown at [`Shaarav_Agarwal.md`](./Shaarav_Agarwal.md)).
- `01_books_api_to_sqlite.py` — Problem 1.1: fetches book data from Open Library's REST API (falls back to `sample_books.json` if offline), stores unique records in SQLite (`books.db`), and prints them.
- `02_student_scores_viz.py` — Problem 1.2: fetches student test scores from a JSON endpoint (`sample_scores.json` served via local HTTP server, with file fallback), calculates the average, and saves `student_scores_chart.png`.
- `03_csv_users_to_sqlite.py` — Problem 1.3: reads `sample_users.csv`, validates names/emails, skips invalid and duplicate rows, and inserts into SQLite (`users.db`).

## How to Run

### Option 1 — Using `uv` (recommended)
```bash
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt

python 01_books_api_to_sqlite.py

# Optional: serve sample_scores.json over local HTTP for 1.2
python -m http.server 8000 &
python 02_student_scores_viz.py

python 03_csv_users_to_sqlite.py
```

Or without manually creating a venv:
```bash
uv run --with requests 01_books_api_to_sqlite.py
uv run --with requests --with matplotlib 02_student_scores_viz.py
python3 03_csv_users_to_sqlite.py
```

### Option 2 — Standard Python `venv`
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python 01_books_api_to_sqlite.py
python 02_student_scores_viz.py
python 03_csv_users_to_sqlite.py
```
