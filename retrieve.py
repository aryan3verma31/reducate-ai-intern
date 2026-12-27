"""Retrieval over the page-tagged chunks, with no external services.

Three methods are provided so the before/after comparison in the assignment
can change one thing at a time:

    bm25    keyword ranking with BM25 (default)
    tfidf   cosine similarity over term counts
    window  no ranking: the first N chunks, as a naive baseline

Every result carries the page number it came from.
"""
import json
import math
import re
from collections import Counter

TOKEN = re.compile(r"[a-z0-9]+")
STOP = set("""a an and are as at be by for from has have in is it its of on or that the to was were will with
this these those which who whom whose what when where why how not no if then than there their they them he she
you your i we our us do does did done can could should would may might must about into over under between""".split())


def tokenize(text: str):
    return [w for w in TOKEN.findall(text.lower()) if w not in STOP and len(w) > 1]


def load_chunks(path="data/chunks.json"):
    with open(path) as f:
        return json.load(f)["chunks"]


class BM25:
    def __init__(self, chunks, k1=1.5, b=0.75):
        self.chunks = chunks
        self.docs = [tokenize(c["text"]) for c in chunks]
        self.k1, self.b = k1, b
        self.avg = sum(len(d) for d in self.docs) / max(1, len(self.docs))
        self.freqs = [Counter(d) for d in self.docs]
        df = Counter()
        for d in self.docs:
            for term in set(d):
                df[term] += 1
        n = len(self.docs)
        self.idf = {t: math.log(1 + (n - c + 0.5) / (c + 0.5)) for t, c in df.items()}

    def search(self, query, k=6):
        q = tokenize(query)
        scored = []
        for i, freq in enumerate(self.freqs):
            score = 0.0
            dl = len(self.docs[i])
            for term in q:
                if term not in freq:
                    continue
                idf = self.idf.get(term, 0.0)
                tf = freq[term]
                score += idf * (tf * (self.k1 + 1)) / (tf + self.k1 * (1 - self.b + self.b * dl / self.avg))
            if score > 0:
                scored.append((score, i))
        scored.sort(reverse=True)
        return [self.chunks[i] for _, i in scored[:k]]


class Tfidf:
    def __init__(self, chunks):
        self.chunks = chunks
        self.docs = [Counter(tokenize(c["text"])) for c in chunks]
        df = Counter()
        for d in self.docs:
            for term in d:
                df[term] += 1
        n = len(self.docs)
        self.idf = {t: math.log((1 + n) / (1 + c)) + 1 for t, c in df.items()}
        self.vectors = []
        for d in self.docs:
            vec = {t: (1 + math.log(c)) * self.idf.get(t, 0.0) for t, c in d.items()}
            norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
            self.vectors.append({t: v / norm for t, v in vec.items()})

    def search(self, query, k=6):
        q = Counter(tokenize(query))
        qvec = {t: (1 + math.log(c)) * self.idf.get(t, 0.0) for t, c in q.items()}
        norm = math.sqrt(sum(v * v for v in qvec.values())) or 1.0
        qvec = {t: v / norm for t, v in qvec.items()}
        scored = []
        for i, vec in enumerate(self.vectors):
            score = sum(v * qvec.get(t, 0.0) for t, v in vec.items())
            if score > 0:
                scored.append((score, i))
        scored.sort(reverse=True)
        return [self.chunks[i] for _, i in scored[:k]]


class Window:
    def __init__(self, chunks, k=6):
        self.chunks, self.k = chunks, k

    def search(self, query, k=6):
        return self.chunks[: max(k, self.k)]


def build(method: str, chunks):
    method = (method or "bm25").lower()
    if method == "bm25":
        return BM25(chunks)
    if method == "tfidf":
        return Tfidf(chunks)
    if method == "window":
        return Window(chunks)
    raise SystemExit(f"unknown retrieval method: {method}")
