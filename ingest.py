"""Turn a PDF into per-page text and page-tagged chunks.

Usage:
    python ingest.py --pdf data/document.pdf --chunk-words 180 --overlap-words 40

Writes data/pages.json (one entry per page) and data/chunks_<chunk-words>.json
(each chunk keeps the page number it came from, so answers can cite it).
"""
import argparse
import json
import os
import re

from pypdf import PdfReader


def clean(text: str) -> str:
    text = text.replace("\u00ad", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def chunk_page(text: str, chunk_words: int, overlap: int):
    words = text.split()
    if not words:
        return []
    step = max(1, chunk_words - overlap)
    chunks = []
    for start in range(0, len(words), step):
        piece = words[start:start + chunk_words]
        if len(piece) < 25 and chunks:
            break
        chunks.append(" ".join(piece))
        if start + chunk_words >= len(words):
            break
    return chunks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--out-dir", default="data")
    ap.add_argument("--chunk-words", type=int, default=180)
    ap.add_argument("--overlap-words", type=int, default=40)
    args = ap.parse_args()

    reader = PdfReader(args.pdf)
    pages = []
    chunks = []
    for i, page in enumerate(reader.pages, start=1):
        text = clean(page.extract_text() or "")
        pages.append({"page": i, "text": text})
        for j, piece in enumerate(chunk_page(text, args.chunk_words, args.overlap_words)):
            chunks.append({"id": f"p{i}c{j}", "page": i, "text": piece})

    os.makedirs(args.out_dir, exist_ok=True)
    with open(os.path.join(args.out_dir, "pages.json"), "w") as f:
        json.dump({"source": os.path.basename(args.pdf), "pages": pages}, f, indent=1)
    out = os.path.join(args.out_dir, f"chunks_{args.chunk_words}.json")
    with open(out, "w") as f:
        json.dump({
            "source": os.path.basename(args.pdf),
            "chunk_words": args.chunk_words,
            "overlap_words": args.overlap_words,
            "chunks": chunks,
        }, f, indent=1)
    # keep the default path pointing at the most recent ingest
    with open(os.path.join(args.out_dir, "chunks.json"), "w") as f:
        json.dump({"source": os.path.basename(args.pdf), "chunk_words": args.chunk_words,
                   "overlap_words": args.overlap_words, "chunks": chunks}, f, indent=1)

    print(f"{len(pages)} pages, {len(chunks)} chunks (chunk_words={args.chunk_words}) -> {out}")


if __name__ == "__main__":
    main()
