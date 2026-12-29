import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from search import search
from translate import add_rails_words

QUESTIONS = json.loads((Path(__file__).parent / "questions.json").read_text())
LIMIT = 5


# A result is right if it's in the right guide, in the right section or anywhere under it.
def is_right(result, answers):
    headings = result["path"].split(" > ")
    return any(result["guide"] == answer["guide"] and answer["heading"] in headings for answer in answers)


# Where the first right result is: 1 for the top, None if it isn't there.
def first_right(results, answers):
    return next((place for place, result in enumerate(results, 1) if is_right(result, answers)), None)


def score(name, plain):
    rows = [row for row in QUESTIONS if row["set"] == name]
    questions = [row["question"] for row in rows]
    if not plain:
        with ThreadPoolExecutor(max_workers=5) as pool:
            questions = list(pool.map(add_rails_words, questions))
    places = [first_right(search(question, LIMIT), row["answers"]) for question, row in zip(questions, rows)]
    print(f"\n{name}: right section first {places.count(1)}/{len(rows)}, in the top {LIMIT} {len(rows) - places.count(None)}/{len(rows)}")
    for row, place in zip(rows, places):
        print(f"  {place or '❌'}  {row['question']}")


# Improve the search using "tune" only. "check" shows whether it got better on questions it wasn't tuned for.
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--plain", action="store_true", help="search with the question alone, without Rails words from Claude")
    plain = parser.parse_args().plain
    score("tune", plain)
    score("check", plain)
