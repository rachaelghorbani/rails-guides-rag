# Rails guides RAG

Ask a question about Ruby on Rails in everyday words. It finds the right sections of the official Rails guides, answers from them, and links to the ones it used. If the guides don't cover it, it's told to say so.

```
$ python answer.py "How do I link employees to their manager in the same table?"

Use a self-join: the table is joined with itself [1], so on `Employee` declare
`has_many :subordinates` and `belongs_to :manager` ...

[1] Active Record Associations > Advanced Associations > Self Joins
    https://guides.rubyonrails.org/v8.1/association_basics.html#self-joins
```

*A real answer, shortened.*

## What made the search better

The first version searched with the question as it was typed. It did badly, because people ask in everyday words and the guides use Rails names. Someone asks how to "only allow certain form fields to be saved", and the guides call that strong parameters.

So a small Claude model now adds the Rails words to the question before the search:

> How do I only allow certain form fields to be saved? **(Strong parameters, permit, require, params)**

| | Question only | With Rails words |
|---|---|---|
| Right section in the top 5, 20 questions used while improving it | 13 | 20 |
| Right section in the top 5, 20 questions held back | 11 | 19 |
| Right section first, all 40 | 17 | 31 to 32 |

The second row is the one that counts: those questions weren't used to choose the change. The numbers with Rails words come from three runs, and the top 5 scores were the same in each.

## How it works

```mermaid
flowchart LR
    Guides[Rails guides] -->|split by heading| Pieces -->|local model| DB[(Postgres with pgvector)]
    Question -->|small Claude model| Words[Question with Rails words]
    Words -->|local model| DB
    DB -->|5 closest pieces| Claude
    Claude --> Answer[Answer with links]
```

- **Splitting.** `split.py` cuts each guide at its headings, and long sections between paragraphs. It knows that `#` starts a heading in Markdown but a comment in Ruby. Every piece keeps the headings above it, like `Active Record Validations > Validations > presence`.
- **Searching.** A small open model, [bge-small-en-v1.5](https://huggingface.co/BAAI/bge-small-en-v1.5), turns each piece into numbers that stand for its meaning. It's downloaded from Hugging Face the first time, then runs on your computer. pgvector finds the pieces closest to the question. With 3,702 pieces, Postgres can compare them all in a few hundredths of a second, so there's no index to tune.
- **Links.** `links.py` follows the same rules the guides website uses to name its sections. All 2,753 links were checked against the live site.
- **Answering.** Claude gets the 5 pieces through the API's search result blocks, which record the paragraph behind each part of the answer. If an answer doesn't cite anything, the code doesn't show it.

## Checking the answers

`evals/check_answers.py` asks the 20 held-back questions, plus 8 the guides shouldn't cover, like taking payments with Stripe. In one run:

- 19 of 20 answers cited the right section. The other one said its sections didn't show the whole answer.
- 7 of 8 questions got "The Rails guides don't seem to cover this." The other was about Devise, which the guides do mention in an example, so it explained that example.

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

python download.py          # gets the guides from Rails 8.1.4.1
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
- The search still misses one question, about making the database refuse an order for a customer that doesn't exist. Claude adds the right words, "foreign key constraints", but other sections score higher.
- The local model reads about 512 tokens. 24 of the 3,702 pieces are longer, so the end of those can't be found.
- Release notes are left out, because they describe old versions of Rails.
- It doesn't remember earlier questions.

## Layout

```
download.py    gets the Rails guides
split.py       cuts them into pieces
links.py       makes the link to each section
index.py       stores the pieces in Postgres
translate.py   adds Rails words to a question
search.py      finds the closest pieces
answer.py      writes the answer with its sources
evals/         the questions and the scoring
tests/         tests with no model calls
```

The guides belong to the Rails project and are licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). They're downloaded, not stored here.
