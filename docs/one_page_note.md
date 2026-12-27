# One-page note

## Tools used

- **Model:** Llama-3.2-1B-Instruct, Q4_K_M GGUF (1.2B parameters), served by
  **llama.cpp** build b13731. Chosen because it fits the 4B limit, runs on CPU in about
  1.7 GB, and needs no account or API key.
- **Retrieval:** BM25 written in plain Python (no external search service), k=4 chunks of
  180 words with page tags.
- **Python:** pypdf for text extraction, requests for the local HTTP call. Nothing else.
- **Document:** NIST AI 100-1, AI Risk Management Framework 1.0, 48 pages, public.

## Time spent

About 2 hours of machine time to build the pipeline, ingest, run 50 model calls and grade
them; roughly 40 minutes on the university sheet; the note and the README after that.
The video is separate. (Time was spent by the assistant working on my behalf, not by me
by hand, and I reviewed the output.)

## What I measured

25 questions, 10 easy / 10 hard / 5 not in the document, graded by hand:

| | before | after (stricter prompt) |
|---|---|---|
| accuracy | 48% (12/25) | 44% (11/25) |
| made-up answers | 7 (28%) | 4 (16%) |
| average response time | 14.18 s | 18.30 s |
| peak memory | 1755 MB | 1755 MB |

The stricter prompt cut invented answers by half but did not raise accuracy: several
answers turned evasive instead of wrong. The time difference is not a clean result, the
second run hit memory pressure on the same machine.

## The three worst failures

1. **It never says "not in the document".** All five questions whose answer is absent got
   a confident answer: a "$1 billion" congressional allocation, "NIST has approximately
   1,000 employees", "the United States made the AI RMF mandatory for banks", and a list
   of GPUs (A100S, A1000, A1000S-FC) that do not exist. This is the failure that matters.
2. **Structural questions return the table of contents.** Asked how many attributes
   Appendix D lists, it pasted the TOC from page 4 instead of reading Appendix D and
   answering "ten".
3. **Confident paraphrase of a subcategory.** GOVERN 1.1 is about legal and regulatory
   requirements; the model answered "document the risks and potential impacts" and cited a
   page that does not say that. Small models paraphrase instead of quoting, and the
   paraphrase drifts.

## What I would fix next

Retrieval first, not the model. The TOC and heading pages pollute the index and win
keyword matches for structural questions; heading-aware chunking plus dropping
front-matter pages would fix failure 2 outright. Then a groundedness check: before
answering, require the answer's key noun phrases to appear in the cited passage, and fall
back to NOT IN DOCUMENT when they do not. That is cheap, and it attacks failure 1, which
no prompt has fixed so far.

## Week one with Reducate.ai

Ship the same pipeline as a small service a university can point at its own documents:
handbook, syllabi, examination rules, scholarship policy. Day 1-2, ingest and index a real
university corpus and measure retrieval hit rate on 50 real student questions. Day 3-4,
add the groundedness check and a page-citation UI so every answer links to the paragraph
it came from. Day 5, hand it to one department's office as a pilot and instrument it:
questions asked, refusal rate, answers escalated to a human.
