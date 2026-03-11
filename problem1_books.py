import requests
import sqlite3
import json
import os

def setup_database():
    conn = sqlite3.connect('books.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            author TEXT,
            publication_year TEXT
        )
    ''')
    conn.commit()
    return conn

DEFAULT_BOOKS_API_URL = os.environ.get(
    "BOOKS_API_URL",
    "https://openlibrary.org/search.json?q=python&limit=10",
).strip()

SAMPLE_BOOKS_JSON = os.path.join(os.getcwd(), "sample_books.json")

def _normalize_openlibrary_docs(data):
    books = []
    for item in data.get("docs", []):
        title = item.get("title", "Unknown Title")

        # Authors can be a list
        authors = item.get("author_name", ["Unknown Author"])
        author = ", ".join(authors) if authors else "Unknown Author"

        pub_year = str(item.get("first_publish_year", "Unknown"))
        books.append((title, author, pub_year))
    return books

def _normalize_simple_list(data):
    # Expected: [{"title": "...", "author": "...", "publication_year": "..."}]
    books = []
    for item in data:
        title = item.get("title", "Unknown Title")
        author = item.get("author", "Unknown Author")
        pub_year = str(item.get("publication_year", "Unknown"))
        books.append((title, author, pub_year))
    return books

def fetch_books():
    # Fetch from external REST API; fall back to local sample JSON if offline.
    print(f"Fetching books from API ({DEFAULT_BOOKS_API_URL})...")
    try:
        response = requests.get(DEFAULT_BOOKS_API_URL, timeout=15)
        response.raise_for_status()
        data = response.json()
        if isinstance(data, dict) and "docs" in data:
            return _normalize_openlibrary_docs(data)
        if isinstance(data, list):
            return _normalize_simple_list(data)
        raise ValueError("Unexpected API response shape")
    except Exception as e:
        print(f"API fetch failed ({e}). Falling back to local file: {SAMPLE_BOOKS_JSON}")

    if os.path.exists(SAMPLE_BOOKS_JSON):
        with open(SAMPLE_BOOKS_JSON, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            return _normalize_simple_list(data)

    print("No fallback data found.")
    return []

def save_books(conn, books):
    cursor = conn.cursor()
    # If the database already contains duplicates, creating a unique index will fail.
    # De-duplicate first, then enforce uniqueness going forward.
    cursor.execute(
        """
        DELETE FROM books
        WHERE rowid NOT IN (
            SELECT MIN(rowid)
            FROM books
            GROUP BY title, author, publication_year
        )
        """
    )
    cursor.execute(
        """
        CREATE UNIQUE INDEX IF NOT EXISTS idx_books_unique
        ON books(title, author, publication_year)
        """
    )
    cursor.executemany(
        """
        INSERT OR IGNORE INTO books (title, author, publication_year)
        VALUES (?, ?, ?)
        """,
        books,
    )
    conn.commit()

def display_books(conn):
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM books')
    rows = cursor.fetchall()
    print("--- Books in Database ---")
    for row in rows:
        print(f"ID: {row[0]} | Title: {row[1]} | Author: {row[2]} | Year: {row[3]}")

if __name__ == "__main__":
    conn = setup_database()
    books_data = fetch_books()
    if books_data:
        print(f"Saving {len(books_data)} books to database...")
        save_books(conn, books_data)

    display_books(conn)
    conn.close()
