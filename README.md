# AI/ML Assignment – Problems 1–3

## After cloning (installation)

Create and activate a virtual environment, then install dependencies:

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run

Run each script:

```bash
python problem1_books.py
python problem2_scores.py
python problem3_csv_import.py
```

### Notes
- `problem1_books.py` fetches books from a REST API (default: OpenLibrary). If the API is unreachable, it falls back to `sample_books.json`.
  - Override API URL with: `BOOKS_API_URL="https://..." python problem1_books.py`
- `problem2_scores.py` fetches student scores from an API if `SCORES_API_URL` is set; otherwise it uses mock JSON and generates `student_scores_chart.png`.
  - Example: `SCORES_API_URL="https://..." python problem2_scores.py`
- `problem3_csv_import.py` imports `users.csv` into `users_data.db`.

## Links requested
- **Most complex Python code**: [`problem1_books.py`](problem1_books.py)
- **Most complex database code**: [`problem3_csv_import.py`](problem3_csv_import.py) (SQLite table creation, unique constraint handling, insert logic)