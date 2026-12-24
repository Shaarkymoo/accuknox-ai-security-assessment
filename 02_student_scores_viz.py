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
