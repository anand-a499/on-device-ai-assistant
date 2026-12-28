"""
python evaluate.py embed     -> results_embed.csv   (before)
python evaluate.py hybrid    -> results_hybrid.csv  (after)
Mark the 'correct' and 'made_up' columns with 1 or 0, then:
python evaluate.py score results_embed.csv
"""
import csv
import sys
import time
import ollama
from rag import Assistant, LLM, EMBEDDER


def run(mode):
    assistant = Assistant()
    with open("questions.csv", encoding="utf-8-sig") as f:
        questions = [q for q in csv.DictReader(f) if (q.get("question") or "").strip()]
    if not questions:
        sys.exit("questions.csv has no questions yet.")
    assistant.answer("warm up", mode)  # so model loading is not timed
    rows = []
    for q in questions:
        start = time.perf_counter()
        answer, passages = assistant.answer(q["question"], mode)
        rows.append({**q, "answer": answer,
                     "pages": " ".join(str(p["page"]) for p in passages),
                     "seconds": round(time.perf_counter() - start, 2),
                     "correct": "", "made_up": ""})
        print(len(rows), q["question"])
    with open(f"results_{mode}.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    for m in ollama.ps()["models"]:
        if m["model"].startswith((LLM, EMBEDDER)):
            print(f"Model memory: {m['model']} {m['size'] / 1e9:.2f} GB")


def score(path):
    with open(path, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if any(r["correct"] not in ("0", "1") or r["made_up"] not in ("0", "1") for r in rows):
        sys.exit("Fill 'correct' and 'made_up' with 1 or 0 on every row first.")
    n = len(rows)
    print(f"Accuracy: {sum(int(r['correct']) for r in rows) / n:.0%}")
    print(f"Made-up rate: {sum(int(r['made_up']) for r in rows) / n:.0%}")
    print(f"Average time: {sum(float(r['seconds']) for r in rows) / n:.2f} s")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "score":
        score(sys.argv[2])
    elif len(sys.argv) == 2 and sys.argv[1] in ("embed", "hybrid"):
        run(sys.argv[1])
    else:
        print(__doc__)
