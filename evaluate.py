"""Run the 25-question evaluation and write a results CSV.

    python evaluate.py --questions eval/questions.csv --retrieval bm25 \
        --chunks data/chunks_180.json --out eval/results_bm25.csv

The script fills in what a machine can measure: the answer, the pages cited,
the response time, the token counts and the server's peak memory. The columns
that need human judgement (correct Y/N, hallucinated Y/N, notes) are written
empty on purpose and filled in by hand afterwards.

--resume continues an interrupted run and keeps every finished row, so the
whole thing can be run in pieces.
"""
import argparse
import csv
import os
import sys

from ask import ask

FIELDS = [
    "id", "difficulty", "question", "expected_answer", "answer_in_document",
    "answer", "pages_cited", "response_time_s", "prompt_tokens", "completion_tokens",
    "server_peak_rss_mb", "correct", "hallucinated", "notes",
]


def load_done(path):
    if not os.path.exists(path):
        return {}
    with open(path) as f:
        return {r["id"]: r for r in csv.DictReader(f) if (r.get("answer") or "").strip()}


def write(path, rows):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--questions", default="eval/questions.csv")
    ap.add_argument("--out", default="eval/results_bm25.csv")
    ap.add_argument("--retrieval", default="bm25", choices=["bm25", "tfidf", "window"])
    ap.add_argument("--k", type=int, default=4)
    ap.add_argument("--chunks", default="data/chunks_180.json")
    ap.add_argument("--limit", type=int, default=0, help="stop after N new questions this call")
    ap.add_argument("--prompt-variant", default="base", choices=["base", "strict"])
    ap.add_argument("--resume", action="store_true")
    args = ap.parse_args()

    with open(args.questions) as f:
        questions = [r for r in csv.DictReader(f) if (r.get("question") or "").strip()]
    if not questions:
        sys.exit("eval/questions.csv has no questions yet")

    done = load_done(args.out) if args.resume else {}
    rows = [done.get(q["id"]) for q in questions if q["id"] in done]
    pending = [q for q in questions if q["id"] not in done]
    if args.limit:
        pending = pending[: args.limit]

    for q in pending:
        try:
            out = ask(q["question"], args.retrieval, args.k, args.chunks, variant=args.prompt_variant)
            row = {
                "id": q["id"],
                "difficulty": q.get("difficulty", ""),
                "question": q["question"],
                "expected_answer": q.get("expected_answer", ""),
                "answer_in_document": q.get("answer_in_document", ""),
                "answer": out["answer"],
                "pages_cited": " ".join(f"p.{p}" for p in out["pages"]),
                "response_time_s": out["response_time_s"],
                "prompt_tokens": out["prompt_tokens"],
                "completion_tokens": out["completion_tokens"],
                "server_peak_rss_mb": out["server_peak_rss_mb"],
                "correct": "",
                "hallucinated": "",
                "notes": "",
            }
        except Exception as exc:  # keep going, record the failure
            row = {k: "" for k in FIELDS}
            row.update({"id": q["id"], "difficulty": q.get("difficulty", ""),
                        "question": q["question"], "answer": f"ERROR: {exc}"})
        rows.append(row)
        write(args.out, rows)
        print(f"{q['id']:>3} {row['response_time_s']!s:>6} {str(row['answer'])[:80]}", flush=True)

    rows = [r for r in rows if r]
    times = [float(r["response_time_s"]) for r in rows if r.get("response_time_s") not in ("", None)]
    if times:
        print(f"\n{len(rows)}/{len(questions)} done, average {sum(times)/len(times):.2f}s, slowest {max(times):.2f}s")
    print(f"written to {args.out} - grade the correct and hallucinated columns by hand")


if __name__ == "__main__":
    main()
