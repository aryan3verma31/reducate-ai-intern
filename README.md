# On-device document assistant (Reducate.ai assignment, AI and Data Science Intern)

A question answering assistant that runs entirely on the machine it is installed on.
No paid API, no cloud model. You give it a public PDF of 40 pages or more; it answers
questions from that document and shows the page it used for every answer.

**Model:** Llama-3.2-1B-Instruct, Q4_K_M quantisation, 1.2 billion parameters (under the
4 billion limit), run with llama.cpp. **Document used here:** NIST AI 100-1, *Artificial
Intelligence Risk Management Framework (AI RMF 1.0)*, January 2023, 48 pages, public
(`data/document.pdf`, https://doi.org/10.6028/NIST.AI.100-1).

## What it scores (measured, not estimated)

25 questions: 10 easy, 10 hard, 5 whose answer is not in the document. Graded by hand
against the document, one row at a time, in `eval/results_bm25.csv`.

| what | result |
|---|---|
| accuracy | 12 / 25 = 48% (easy 6/10, hard 6/10, not-in-document 0/5) |
| made-up answers | 7 / 25 = 28% |
| average response time | 14.18 s |
| slowest response | 21.84 s |
| peak memory of the model server | 1755 MB |

Machine: 1 CPU thread, no GPU, 2 GB RAM, Ubuntu 22.04, llama.cpp build b13731.
These numbers are from that machine only; a laptop with a GPU will be much faster.

Before/after (one changed setting: a stricter system prompt) is in `eval/comparison.md`.
The short version: invented answers fell from 7 to 4, accuracy did not improve
(48% to 44%), because some answers became evasive instead of wrong.

## Run it in under ten minutes

1. Get llama.cpp and a small model. Any GGUF under 4B parameters works; this repo was
   tested with Llama-3.2-1B-Instruct Q4_K_M.

   ```
   # prebuilt binaries: https://github.com/ggml-org/llama.cpp/releases
   curl -L -o llama.tar.gz https://github.com/ggml-org/llama.cpp/releases/download/b13731/llama-b13731-bin-ubuntu-x64.tar.gz
   tar xzf llama.tar.gz
   curl -L -o Llama-3.2-1B-Instruct-Q4_K_M.gguf \
     https://huggingface.co/bartowski/Llama-3.2-1B-Instruct-GGUF/resolve/main/Llama-3.2-1B-Instruct-Q4_K_M.gguf
   ./llama-b13731/llama-server -m Llama-3.2-1B-Instruct-Q4_K_M.gguf --port 8474 -c 2048 -t 4
   ```

   Ollama works too if you prefer it: `ollama pull llama3.2:1b`, then point
   `LOCAL_LLM_URL` at it (the chat endpoint is OpenAI-compatible on both).

2. Python 3.10 or newer:

   ```
   python -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. Ingest the document and ask something:

   ```
   python ingest.py --pdf data/document.pdf --chunk-words 180 --overlap-words 40
   python ask.py "What are the four functions of the AI RMF Core?"
   ```

   The answer comes back with the pages it used, the time it took and the memory the
   model server is holding.

4. Run the whole evaluation:

   ```
   python evaluate.py --retrieval bm25 --k 4 --chunks data/chunks_180.json \
       --out eval/results_bm25.csv --resume
   ```

   `--resume` continues an interrupted run and keeps finished rows, so the 25 questions
   can be run in pieces on a slow machine.

## What is here

| file | what it does |
|---|---|
| `ingest.py` | turns the PDF into per-page text and page-tagged chunks |
| `retrieve.py` | ranks chunks by BM25, TF-IDF, or a naive first-pages baseline |
| `ask.py` | retrieves, prompts the local model, prints the answer, the pages and the timing |
| `evaluate.py` | runs the 25 questions and writes a results CSV (resumable) |
| `compare.py` | builds the before/after table from two result CSVs |
| `eval/questions.csv` | the 25 questions, with the expected answer for each |
| `eval/results_bm25.csv` | every answer, page cited, time, memory, and the hand grading |
| `eval/results_strict.csv` | the same 25 questions with the stricter prompt |
| `eval/comparison.md` | before/after table |
| `universities/scoring.csv` | 25 private universities, scored, with sources and honest unknowns |
| `universities/README.md` | the rubric and the weights |
| `docs/one_page_note.md` | the one-page note |

## Honest limits

- The grading in the CSVs is human judgement. Nothing in this repo fills those columns.
- The university sheet is the thinnest part: NAAC grade and student strength are sourced
  for most rows, programme counts, fees and AI announcements are marked `unknown` where
  a public source was not read. Unknowns are left out of the score, not guessed.
- The demo video is not in this repo; it is the author's own recording.
