# Rails guides RAG

Ask a question about Ruby on Rails in everyday words. It finds the right sections of the official Rails guides and the [strong_migrations](https://github.com/ankane/strong_migrations) docs, answers from them, and links to the ones it used. If they don't cover it, it's told to say so.

![A question in everyday words gets Rails words added, finds the matching sections, and gets an answer with links. A question about Stripe gets told the docs don't cover it.](docs/demo.svg)

*Real output. I shortened the answer and changed the timing.*

## What made the search better

The first version searched with the question as it was typed. It did badly, because people ask in everyday words and the guides use Rails names. Someone asks how to "only allow certain form fields to be saved", and the guides call that strong parameters.

So a small Claude model now adds the Rails words to the question before the search:

> How do I only allow certain form fields to be saved? **(Strong parameters, permit, require, params)**

Without those words, the Strong Parameters section isn't in the top 5 for this question. With them, it is.

| | Question only | With Rails words |
|---|---|---|
| Right section in the top 5, 20 questions used while improving it | 13 | 20 |
| Right section in the top 5, 20 questions held back | 11 | 18 to 19 |
| Right section first, all 40 | 17 | 29 to 34 |

The second row is the one that counts: those questions weren't used to choose the change. The numbers with Rails words come from 11 runs. They change a little, because Claude doesn't always add the same words.

## Why it has a second source

I asked it "how do we perform migrations with no downtime on large tables", and it could only give part of an answer. Better searching couldn't fix that, because the Rails guides don't explain it. The strong_migrations docs do, so I added them. Now it answers with adding indexes concurrently and backfilling in batches.

Searching with and without the new docs gave the same scores on the 40 older questions.

## How it works

```mermaid
flowchart LR
    Guides[Rails guides and strong_migrations docs] -->|split by heading| Pieces -->|local model| DB[(Postgres with pgvector)]
    Question -->|small Claude model| Words[Question with Rails words]
    Words -->|local model| DB
    DB -->|5 closest pieces| Claude
    Claude --> Answer[Answer with links]
```

- **Splitting.** `split.py` cuts each guide at its headings, and long sections between paragraphs. It knows that `#` starts a heading in Markdown but a comment in Ruby. Every piece keeps the headings above it, like `Active Record Validations > Validations > presence`.
- **Searching.** A small open model, [bge-small-en-v1.5](https://huggingface.co/BAAI/bge-small-en-v1.5), turns each piece into numbers that stand for its meaning. It's downloaded from Hugging Face the first time, then runs on your computer. pgvector finds the pieces closest to the question. With 3,790 pieces, Postgres can compare them all in a few hundredths of a second, so there's no index to tune.
- **Links.** `links.py` follows the same rules the guides website uses to name its sections. All 2,753 of those links were checked against the live site. GitHub names sections differently, so the strong_migrations links follow GitHub's rules, and were checked against its page.
- **Answering.** Claude gets the 5 pieces through the API's search result blocks, which record the paragraph behind each part of the answer. If an answer doesn't cite anything, the code doesn't show it.

## Checking the answers

`evals/check_answers.py` asks the 20 held-back questions, plus 8 the docs shouldn't cover, like taking payments with Stripe. In one run:

- 19 of 20 answers cited the right section. The other one suggested a foreign key, which is right, but took it from the strong_migrations docs instead of the guide section I expected.
- For 7 of the other 8, it said the docs don't seem to cover this. The last one was about Devise, which the guides do mention in an example, so it explained that example.

This checks where an answer comes from, not whether every sentence is right.

```bash
python -m unittest               # free, no model calls
python -m evals.run              # score the search, about a cent
python -m evals.run --plain      # score it without Rails words, free
python -m evals.check_answers    # check the answers, about 60 cents
```

## Setup

You need Python 3, Postgres with [pgvector](https://github.com/pgvector/pgvector), and a Claude API account. It was tested on Python 3.15 and Postgres 18. An answer costs about 2 cents.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python download.py          # gets the Rails 8.1.4.1 guides and strong_migrations 3.0.0
createdb rails_guides
python index.py             # splits and stores them
```

Sign in with `ant auth login`, or set `ANTHROPIC_API_KEY`. Then ask something:

```bash
python answer.py "How do I run a job every night?"
python search.py "How do I run a job every night?"    # only the sections, no answer
```

`index.py` replaces the `sections` table each time it runs.

## Known limits

- The test is small, and its questions were written for this project. They don't come from real users.
- The search misses one question in most runs, about making the database refuse an order for a customer that doesn't exist. Claude adds the right words, "foreign key constraints", but other sections score higher.
- It's better at how to fix a problem than how to find one. "How do I find n+1 queries" gets the sections on fixing them, but misses Verbose Query Logs, which shows the line of code behind each query.
- The local model reads about 512 tokens. 24 of the 3,790 pieces are longer, so the end of those can't be found.
- Release notes are left out, because they describe old versions of Rails.
- It doesn't remember earlier questions.

## Layout

```
download.py    gets the guides and docs
split.py       cuts them into pieces
links.py       makes the link to each section
index.py       stores the pieces in Postgres
translate.py   adds Rails words to a question
search.py      finds the closest pieces
answer.py      writes the answer with its sources
evals/         the questions and the scoring
tests/         tests with no model calls
```

The guides belong to the Rails project and are licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The strong_migrations docs are under the MIT license. Both are downloaded, not stored here.
