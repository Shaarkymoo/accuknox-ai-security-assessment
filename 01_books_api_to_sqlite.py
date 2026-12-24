import json
import sqlite3
import requests

API_URL = "https://openlibrary.org/search.json"
SEARCH_QUERY = "cybersecurity"
LIMIT = 10
DB_FILE = "books.db"
FALLBACK_FILE = "sample_books.json"

try:
    resp = requests.get(API_URL, params={"q": SEARCH_QUERY, "limit": LIMIT}, timeout=10)
    resp.raise_for_status()
    raw_books = resp.json().get("docs", [])
except Exception as e:
    print(f"Could not reach API ({e}), using {FALLBACK_FILE} instead.")
    with open(FALLBACK_FILE, "r", encoding="utf-8") as f:
        raw_books = json.load(f)

conn = sqlite3.connect(DB_FILE)
cur = conn.cursor()

cur.execute("""
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        author TEXT NOT NULL,
        publication_year INTEGER,
        UNIQUE(title, author)
    )
""")

for item in raw_books:
    title = item.get("title", "").strip()
    authors = item.get("author_name") or item.get("author") or "Unknown"
    author = ", ".join(authors) if isinstance(authors, list) else str(authors)
    year = item.get("publication_year") or item.get("first_publish_year")

    if not title:
        continue

    cur.execute(
        "INSERT OR IGNORE INTO books (title, author, publication_year) VALUES (?, ?, ?)",
        (title, author, year),
    )

conn.commit()

rows = cur.execute(
    "SELECT id, title, author, publication_year FROM books ORDER BY publication_year DESC"
).fetchall()

print(f"\nStored {len(rows)} books in {DB_FILE}:\n")
print(f"{'ID':<3} {'Title':<34} {'Author':<20} {'Year'}")
print("-" * 64)
for r in rows:
    print(f"{r[0]:<3} {r[1][:32]:<34} {r[2][:18]:<20} {r[3] or 'N/A'}")

conn.close()
