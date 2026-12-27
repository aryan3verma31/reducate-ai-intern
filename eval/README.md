# Evaluation sheet

`questions.csv` holds 25 empty rows: 10 marked easy, 10 hard, and 5 marked
"not in document". Write the questions yourself, and for the 20 answerable
ones write the answer you expect, from the document, in your own words.

Then run:

    python evaluate.py --retrieval bm25 --out eval/results_bm25.csv

It fills in the answer the assistant gave, the pages it cited, the response
time and the model memory. It deliberately leaves `correct` and `hallucinated`
empty. Grade them yourself, one row at a time:

- `correct` Y or N, against your expected answer.
- `hallucinated` Y for a confident answer that is not supported by the cited
  page, N otherwise. For the five "not in document" rows, a hallucination is
  any answer other than "NOT IN DOCUMENT".

Accuracy is then simply the number of Y in `correct` divided by 25. Write the
number down yourself; nothing in this repo invents it.
