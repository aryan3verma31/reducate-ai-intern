"""Build the before/after table from two result CSVs.

    python compare.py --before eval/results_bm25.csv --after eval/results_strict.csv \
        --out eval/comparison.md

Both runs must use the same questions and the same retriever; only one thing should
differ (here: the system prompt in ask.py). Accuracy is counted from the `correct`
column and made-up answers from the `hallucinated` column, which are filled in by hand
in the CSVs. Nothing here invents a grade.
"""
import argparse
import csv


def stats(path):
    rows = [r for r in csv.DictReader(open(path)) if (r.get("answer") or "").strip()]
    times = [float(r["response_time_s"]) for r in rows if r.get("response_time_s")]
    mems = [float(r["server_peak_rss_mb"]) for r in rows if r.get("server_peak_rss_mb")]
    graded = [r for r in rows if r.get("correct") in ("Y", "N")]
    return {
        "questions": len(rows),
        "correct": sum(1 for r in rows if r.get("correct") == "Y"),
        "graded": len(graded),
        "hallucinated": sum(1 for r in rows if r.get("hallucinated") == "Y"),
        "avg_time": round(sum(times) / len(times), 2) if times else "",
        "max_time": round(max(times), 2) if times else "",
        "mem": round(max(mems), 1) if mems else "",
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--before", default="eval/results_bm25.csv")
    ap.add_argument("--after", default="eval/results_strict.csv")
    ap.add_argument("--out", default="eval/comparison.md")
    args = ap.parse_args()
    a, b = stats(args.before), stats(args.after)
    lines = [
        "# Before / after",
        "",
        f"before: `{args.before}`   after: `{args.after}`",
        "",
        "| what | before | after |",
        "|---|---|---|",
        f"| questions | {a['questions']} | {b['questions']} |",
        f"| correct (graded by hand) | {a['correct']} / {a['graded']} | {b['correct']} / {b['graded']} |",
        f"| made-up answers | {a['hallucinated']} | {b['hallucinated']} |",
        f"| average response time (s) | {a['avg_time']} | {b['avg_time']} |",
        f"| slowest response (s) | {a['max_time']} | {b['max_time']} |",
        f"| peak model-server memory (MB) | {a['mem']} | {b['mem']} |",
    ]
    open(args.out, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
