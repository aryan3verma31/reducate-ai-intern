# Before / after: one changed setting

Same document, same 25 questions, same retriever (BM25, k=4), same model. The single
change is the system prompt: the "after" run adds an explicit rule to use only words and
facts from the passages and never to guess (`ask.py`, `PROMPTS["strict"]`).

Measured on: 25 questions, llama.cpp build b13731, Llama-3.2-1B-Instruct Q4_K_M,
1 CPU thread, no GPU, 2 GB RAM.

| what | before (base prompt) | after (strict prompt) |
|---|---|---|
| accuracy (correct / 25) | 12 / 25 = 48.0% | 11 / 25 = 44.0% |
| easy questions correct (of 10) | 6 | 5 |
| hard questions correct (of 10) | 6 | 6 |
| "not in document" answered correctly (of 5) | 0 | 0 |
| made-up answers (hallucinated) | 7 = 28.0% | 4 = 16.0% |
| average response time | 14.18 s | 18.30 s |
| slowest response | 21.84 s | 57.23 s |
| peak model-server memory | 1755 MB | 1773 MB |

Reading it honestly: the stricter prompt cut invented answers from 7 to 4, but it did not
raise accuracy (48% to 44%), because several answers became evasive instead of wrong - for
example it stopped inventing a GPU list and instead said "NIST recommends a GPU model"
without naming one. The response-time difference is not a clean result: the second run
happened while the same machine was short of memory, so the slowest answer took 57 s
against 22 s in the first run. Treat the accuracy and hallucination rows as the real
comparison and the timing as noisy.

`python compare.py` rebuilds the numeric table from the two CSVs.
