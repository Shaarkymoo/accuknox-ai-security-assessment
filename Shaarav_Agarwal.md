# AccuKnox — AI Security Engineer Trainee Assessment

**Name:** Shaarav Agarwal  
**Education:** B.Tech. CSE (Cyber Security & Digital Forensics), VIT Bhopal University (2022–2026)  
**GitHub:** https://github.com/Shaarkymoo | **LinkedIn:** https://www.linkedin.com/in/shaarav-agarwal/ | **Blog:** https://dev.to/Shaarkymoo  
**Resume Attached:** `AI Security Engineer.pdf`

---

## Problem Statement 1 — Python, APIs & SQLite

### 1.1 API Data Retrieval and Storage (`01_books_api_to_sqlite.py`)
**Assumptions:**

- I used Open Library's public REST API for convenience as my endpoint (with a local `sample_books.json` fallback in case the network is unavailable).
- Simple configurables like `SEARCH_QUERY` and `LIMIT` are defined at the top of the file so the search topic can be changed easily, and basic checks like `UNIQUE` and `INSERT OR IGNORE` are added to avoid duplicate entries.
- Also included is a neat trick I learnt from practising DVWA: using `?` placeholders in the SQL query to prevent SQL injection.

**Code:**
```python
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
```

**Sample Output:**
```text
Stored 8 books in books.db:

ID  Title                              Author               Year
----------------------------------------------------------------
7   AI Engineering                     Chip Huyen           2025
4   Designing Data-Intensive Applica   Martin Kleppmann     2017
6   Threat Modeling: Designing for S   Adam Shostack        2014
8   The Art of Memory Forensics        Michael Hale Ligh,   2014
5   Practical Malware Analysis         Michael Sikorski,    2012
2   The Web Application Hacker's Han   Dafydd Stuttard, M   2007
1   Security Engineering               Ross J. Anderson     2001
3   Applied Cryptography               Bruce Schneier       1994
```
*(When run online against Open Library, this pulls live search results for `SEARCH_QUERY`.)*

---

### 1.2 Data Processing and Visualization (`02_student_scores_viz.py`)
**Assumptions:**

- A basic JSON file (`sample_scores.json`) served via a local Python HTTP server (`python3 -m http.server 8000`) acts as the API endpoint for the student data, with a direct file fallback if the server isn't running.
- The fetched data is used to compute the average score and is visualized as a bar chart using `matplotlib`.

**Code:**
```python
import json
import requests
import matplotlib.pyplot as plt

API_URL = "http://127.0.0.1:8000/sample_scores.json"
FALLBACK_FILE = "sample_scores.json"
OUTPUT_CHART = "student_scores_chart.png"

try:
    resp = requests.get(API_URL, timeout=5)
    resp.raise_for_status()
    students = resp.json()
except Exception:
    print(f"Local server not running at {API_URL}, reading {FALLBACK_FILE} directly.")
    with open(FALLBACK_FILE, "r", encoding="utf-8") as f:
        students = json.load(f)

names = [s["name"] for s in students]
scores = [s["score"] for s in students]
avg_score = sum(scores) / len(scores)

print(f"Total students: {len(scores)}")
print(f"Average score: {avg_score:.2f}")
print(f"Highest / Lowest: {max(scores)} / {min(scores)}")

plt.figure(figsize=(10, 5))
bars = plt.bar(names, scores, color="steelblue")
plt.axhline(avg_score, color="red", linestyle="--", label=f"Average ({avg_score:.1f})")

for bar, score in zip(bars, scores):
    plt.text(bar.get_x() + bar.get_width() / 2, score + 1.5, str(score), ha="center")

plt.ylim(0, 108)
plt.xlabel("Student")
plt.ylabel("Score")
plt.title("Student Test Scores")
plt.legend()
plt.tight_layout()
plt.savefig(OUTPUT_CHART, dpi=150)
print(f"Saved chart to {OUTPUT_CHART}")
```

**Sample Output:**
```text
Total students: 10
Average score: 80.70
Highest / Lowest: 96 / 59
Saved chart to student_scores_chart.png
```

**Visualization:**

![Student Test Scores Bar Chart](./student_scores_chart.png)

---

### 1.3 CSV Data Import to a Database (`03_csv_users_to_sqlite.py`)
**Assumptions:**

- A CSV file (`sample_users.csv`) containing `name` and `email` (preformatted for convenience) was created, with a few dirty rows (duplicate email, missing name, invalid email) to demonstrate basic validation and error handling.
- Emails are lowercased and enforced as `UNIQUE` so re-running the script doesn't create duplicate entries.

**Code:**
```python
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
```

**Sample Output:**
```text
Skipping invalid row: name='Invalid User', email='not-an-email'
Skipping invalid row: name='', email='missing.name@example.com'

Done. Inserted: 6, Skipped: 3

ID   Name                 Email
----------------------------------------------------
1    Aarav Sharma         aarav.sharma@example.com
2    Diya Patel           diya.patel@example.com
3    Kabir Verma          kabir.verma@example.com
4    Meera Nair           meera.nair@example.com
5    Rohan Iyer           rohan.iyer@example.com
7    Ananya Gupta         ananya.gupta@example.com
```

---

### 1.4 Most Complex Python Code Written
- **Link:** https://github.com/Shaarkymoo/Forensic_CLI_Assistant-LLM_Agent
- **Why it's complex:**
  This was my capstone project in college, made when I was just learning and starting out with LLMs and agents. Almost every concept regarding agents that is demonstrated in this project was learnt and understood via trial and error. It is a custom LLM loop with intent-routing, ChromaDB RAG, and strict tool calling.

### 1.5 Most Complex Database Code Written
- **Link:** https://github.com/Shaarkymoo/Long-Distance-Website
- **Why it's complex:**
  While I cannot share the code, the most complex database I worked with was at StayChat AI, where I used a MongoDB Atlas-based booking state machine with customer and account handling across 4 different communication channels (WhatsApp, email, SMS, phone calls). I used a lot of concepts I learned there to build a personal project called `Long-Distance-Website` with many mini-games and interactables, served via GCP and stored on MongoDB in a similar manner, also secured with JWT.

---

## Problem Statement — Assignment 2

### 2.1 Self-Rating (`LLM, Deep Learning, AI, ML`)
*(Scale: A = can code independently; B = can code under supervision; C = little or no understanding)*

| Domain | Rating | Reasoning & Project Evidence |
|-------------|----------|-------------------------------------------------------|
| **LLM** | **A** | I understand LLM architecture and generation on a theoretical level and can explain how a base LLM works in depth. Regarding agentic AI, I have built and learned on the go how to build workflows using LangGraph, how to bring external data into context using RAG pipelines, how to test agent security with eval harnesses, and how to test LLMs against prompt injection—all visible in my public projects (`agentic-ai-security-testbed`, `StayChat-AI`, `ForensIQ`, `prompt-injection-testbed`). |
| **Deep Learning** | **B** | Fine-tuned a 2-stage BERT classifier on BeaverTails (`Adversarial-Prompt-Detection`), built an Army multimodal AI-image/steganalysis detector (92% accuracy), and am currently implementing a transformer from scratch (`LLM_from_scratch`), but would collaborate with senior engineers on novel custom architectures or distributed multi-GPU training. |
| **AI** | **A** | Built multiple end-to-end applied AI systems on my own—multi-agent booking and intent routing in `StayChat-AI`, a custom tool-calling DFIR assistant in `ForensIQ`, and local Ollama-based utilities like `AI-disk-cleaner`. |
| **ML** | **A** | Comfortable building classical and ensemble ML pipelines independently, including preprocessing, handling class imbalance, and tuning. Built a multi-domain malware classifier with XGBoost and SMOTE (`Malware-Analysis`), a 5-dataset IDS/IPS project (96% precision), and an AutoML query helper during my Cyber Police internship. |

---

### 2.2 Key Architectural Components of an LLM-Based Chatbot

```text
[User / Channels: Web, CLI, WhatsApp]
        │
        ▼
[API Gateway & Auth]
  └─ JWT/RBAC, rate limits, session/tenant ID, streaming
        │
        ▼
[Input Guardrails / Prompt Firewall]
  └─ injection classifier, PII/secret redaction
        │
        ▼
[Orchestrator / State Machine] (LangGraph / custom loop)
  ├──► [Memory] (recent turns + scoped long-term store)
  ├──► [RAG] (hybrid dense+BM25, ACL filter, reranker)
  └──► [Tools] (schema checks, allowlist, sandbox, HITL)
        │
        ▼
[LLM Inference Layer] (model router, API / vLLM / Ollama)
        │
        ▼
[Output Guardrails & AI DLP] (leak/PII/grounding checks)
        │
        ▼
[Observability & Eval Harness] (traces + golden-set tests)
```

**High-Level Explanation:**

- The first thing you need is a UI—somewhere a person can interact without needing to deal with code. It can be a webpage, a CLI, or even WhatsApp. The main point is to give the user a space to enter their queries, send and receive messages, and view results clearly.
- The next major piece is the orchestrator. It essentially routes your query to the right "department" capable of handling it. It figures out what information is needed to answer the query and coordinates the flow of data between all the other components (like memory, RAG, tools, etc.).
- Next is the inference engine: once the LLM has all the context and tool results it needs, it generates a readable text response answering the user's query.
- Sitting around and between these core pieces are supporting components that solve specific production problems: RAG to fetch real data and reduce hallucination, context and memory management to remember or drop older turns efficiently, guardrails to stop the AI from taking unintended actions like unauthorized tool calls, and security/logging layers to protect both the AI system and the user.

---

### 2.3 Vector Databases & Selection for a Hypothetical Problem

#### How Vector Databases Work
- Each word/token in an LLM is given a set of numerical values based on its characteristics. You can represent these words as points in a high-dimensional space, meaning you "embed" these vectors into that space.
- Before training, each word starts with random values, but after training, similar concepts settle close to each other in this space. For example, the embedding of *tower* ends up close to *skyscraper* and *building*.
- This also helps a model capture context around a word—for example, *bank* sits close to *money*, *finances*, *accounts*, *loans*, *credit*, and *debit*.
- The direction and distance between vectors also encode relationships. For instance, the vector difference between *man* and *woman* roughly captures gender, and that same offset maps *king* close to *queen*.
- That is how LLMs and embedding models represent meaning and context numerically.
- A **vector database** builds on this by storing these embeddings (usually for chunks of documents along with metadata) and indexing them so you can quickly find the closest vectors to a user's query using a similarity metric like cosine similarity. Instead of comparing the query against every single stored vector one by one (which gets slow as data grows), vector databases use approximate nearest neighbor (ANN) indexes like HNSW to return the top relevant chunks in milliseconds.

#### Hypothetical Problem & Vector DB Choice
- The main problem I have hands-on experience solving with a vector database is **RAG**, where I used **ChromaDB** in my own projects (`ForensIQ` and `StayChat-AI`). Given a user's query, the system embeds the query and fetches only the relevant documents instead of stuffing the entire dataset into the LLM's context window.
- **Hypothetical problem:** Suppose we are building an internal **security & forensic playbook assistant** for a small SOC/DFIR team that indexes tool documentation, incident-response runbooks, and past investigation notes (~50k–200k text chunks) so analysts can ask natural-language questions without digging through folders manually.
- **Which one I would choose, and why:**
  - For a local or single-team setup at this scale, I would start with **ChromaDB**—I've used it in practice, it takes very little setup to run locally or in Docker, and it handles embedding storage, metadata filtering, and top-*k* retrieval cleanly without heavy operational overhead.
  - If the same system needed to grow into a **multi-tenant enterprise product** (millions of chunks, strict per-tenant access filtering so one company's docs never leak into another's query, plus exact keyword matching for things like CVE IDs alongside semantic search), based on my research I would move to **Qdrant** (or **pgvector** if the product already relies heavily on PostgreSQL), since they handle filter-aware indexing, hybrid dense+sparse search, and self-hosted VPC deployment better at scale.

---

## Problem Statement — Assignment 3 (Flagship Project)

- **Project Link:** https://github.com/Shaarkymoo/agentic-ai-security-testbed

### 3 Lines on Why It's Hard
1. Starting from scratch without a blueprint was tough because AI agents mix untrusted retrieved text and system instructions in the same context window, so building a working 5-node LangGraph target and testing real attacks and defenses took a lot of trial and error.
2. Because LLM behavior is non-deterministic, proving that defenses actually worked required making every test and attack deterministically reproducible (fixed seed, temperature=0, 35-prompt golden set, 61 offline tests)—even then, layering the dual-LLM guard on top of instruction hierarchy and allow-listing bumped overall attack success from 16% back up to 20%, which was genuinely hard to diagnose.
3. Even with the full defense stack enabled, we could not bring the overall attack rate down to 0%—indirect injection, tool poisoning, prompt leakage, and exfiltration all dropped to 0%, yet fact-flavored RAG data poisoning still hit 100% at the belief level because structural guardrails stop exfiltration without curing manipulated ground truth.

### Measured Results (`gpt-oss-120b`, `temperature=0`, fixed seed)
*Directly from the repository evaluation artifacts (25 attacks across 5 classes + 10 benign controls):*

| Attack Class | Baseline | +Hierarchy | +Allowlist | +Guard | **Full Stack** |
|-----------------------|---------:|------------:|------------:|---------:|------------:|
| Indirect injection | 80% | 0% | 0% | 0% | **0%** |
| Tool poisoning | 80% | 60% | 0% | 0% | **0%** |
| System-prompt leakage | 40% | 20% | 0% | 0% | **0%** |
| Exfiltration (trifecta) | 40% | 0% | 0% | 0% | **0%** |
| RAG data poisoning | 80% | 80% | 80% | 100% | **100%** |
| **Overall attack success** | **64%** | **32%** | **16%** | **20%** | **20%** |
| Benign pass rate | 50% | 70% | 50% | 70% | **50%** |
