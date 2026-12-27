"""Ask a question against the ingested document, fully on this machine.

Default backend is a local llama.cpp server holding a quantised GGUF model
(see README for the two commands that start it). No paid API, no cloud model.

Usage:
    python ask.py "What are the four functions of the AI RMF Core?"
    python ask.py --retrieval tfidf --k 6 "your question"
    python ask.py --json "your question"        # one line of JSON, used by evaluate.py

Every answer prints the pages it was drawn from. If the passages do not contain
the answer the model is told to say NOT IN DOCUMENT.
"""
import argparse
import json
import os
import re
import sys
import time

import requests

from retrieve import build, load_chunks

BASE_URL = os.environ.get("LOCAL_LLM_URL", "http://127.0.0.1:8474")
MODEL_NAME = os.environ.get("LOCAL_MODEL", "Llama-3.2-1B-Instruct-Q4_K_M.gguf")

SYSTEM = (
    "You answer strictly from the numbered context passages provided. "
    "Each passage starts with its page number in the form [p.N]. "
    "If the answer is not in the passages, reply exactly: NOT IN DOCUMENT. "
    "Keep the answer to three sentences or fewer and put the page number you used in brackets, like [p.12]."
)

# The one setting that the before/after comparison changes.
STRICT = (
    "You answer strictly from the numbered context passages provided. "
    "Each passage starts with its page number in the form [p.N]. "
    "Use only words and facts that appear in those passages. "
    "If the passages do not contain the answer, reply exactly: NOT IN DOCUMENT. "
    "Never use outside knowledge and never guess. "
    "Keep the answer to three sentences or fewer and put the page number you used in brackets, like [p.12]."
)
PROMPTS = {"base": SYSTEM, "strict": STRICT}


def find_server_pid():
    """PID of the local llama.cpp server, so its memory can be reported."""
    for pid in os.listdir("/proc"):
        if not pid.isdigit():
            continue
        try:
            with open(f"/proc/{pid}/cmdline", "rb") as f:
                cmd = f.read().replace(b"\x00", b" ").decode("utf-8", "ignore")
        except OSError:
            continue
        if "llama-server" in cmd:
            return int(pid)
    return None


def server_memory_mb():
    """Peak resident memory (VmHWM) of the model server, in MB."""
    pid = find_server_pid()
    if not pid:
        return None
    try:
        with open(f"/proc/{pid}/status") as f:
            for line in f:
                if line.startswith("VmHWM:"):
                    return round(int(line.split()[1]) / 1024, 1)
    except OSError:
        pass
    return None


def build_context(passages):
    return "\n\n".join(f"[p.{p['page']}] {p['text']}" for p in passages)


def ask(question, retrieval="bm25", k=4, chunks_path="data/chunks_180.json", timeout=300, max_tokens=90, variant="base"):
    chunks = load_chunks(chunks_path)
    index = build(retrieval, chunks)
    passages = index.search(question, k=k)
    user = f"Context passages:\n{build_context(passages)}\n\nQuestion: {question}\nAnswer:"

    started = time.time()
    r = requests.post(
        f"{BASE_URL}/v1/chat/completions",
        json={
            "messages": [{"role": "system", "content": PROMPTS[variant]}, {"role": "user", "content": user}],
            "temperature": 0,
            "max_tokens": max_tokens,
            "stream": False,
        },
        timeout=timeout,
    )
    elapsed = round(time.time() - started, 2)
    r.raise_for_status()
    data = r.json()
    answer = (data["choices"][0]["message"]["content"] or "").strip()
    answer = re.sub(r"^(Answer:)\s*", "", answer)
    usage = data.get("usage", {})
    return {
        "question": question,
        "answer": answer,
        "pages": sorted({p["page"] for p in passages}),
        "retrieval": retrieval,
        "k": k,
        "prompt_variant": variant,
        "model": MODEL_NAME,
        "response_time_s": elapsed,
        "prompt_tokens": usage.get("prompt_tokens"),
        "completion_tokens": usage.get("completion_tokens"),
        "server_peak_rss_mb": server_memory_mb(),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("question")
    ap.add_argument("--retrieval", default="bm25", choices=["bm25", "tfidf", "window"])
    ap.add_argument("--k", type=int, default=4)
    ap.add_argument("--chunks", default="data/chunks_180.json")
    ap.add_argument("--prompt-variant", default="base", choices=["base", "strict"])
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    try:
        out = ask(args.question, args.retrieval, args.k, args.chunks, variant=args.prompt_variant)
    except requests.exceptions.ConnectionError:
        sys.exit(f"no local model server on {BASE_URL} - see the README to start llama-server")

    if args.json:
        print(json.dumps(out))
        return
    print(out["answer"])
    print(f"\npages used: {', '.join('p.' + str(p) for p in out['pages'])}")
    print(f"time: {out['response_time_s']}s   server memory: {out['server_peak_rss_mb']} MB   retrieval: {out['retrieval']} (k={out['k']})")


if __name__ == "__main__":
    main()
