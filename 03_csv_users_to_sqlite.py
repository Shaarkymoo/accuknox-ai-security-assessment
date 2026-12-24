import csv
import sqlite3

CSV_FILE = "sample_users.csv"
DB_FILE = "users.db"

conn = sqlite3.connect(DB_FILE)
cur = conn.cursor()

cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE
    )
""")

inserted = 0
skipped = 0

with open(CSV_FILE, "r", encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f)
    for row in reader:
        name = (row.get("name") or "").strip()
        email = (row.get("email") or "").strip().lower()

        if not name or "@" not in email or "." not in email.split("@")[-1]:
            print(f"Skipping invalid row: name={name!r}, email={email!r}")
            skipped += 1
            continue

        cur.execute(
            "INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)",
            (name, email),
        )
        if cur.rowcount == 1:
            inserted += 1
        else:
            skipped += 1

conn.commit()

print(f"\nDone. Inserted: {inserted}, Skipped: {skipped}\n")
print(f"{'ID':<4} {'Name':<20} {'Email'}")
print("-" * 52)
for r in cur.execute("SELECT id, name, email FROM users ORDER BY id"):
    print(f"{r[0]:<4} {r[1]:<20} {r[2]}")

conn.close()
