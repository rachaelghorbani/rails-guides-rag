import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from answer import NOT_COVERED, write_answer
from evals.run import QUESTIONS
from search import search
from translate import add_rails_words

NOT_COVERED_QUESTIONS = json.loads((Path(__file__).parent / "not_covered.json").read_text())


# Claude's calls run side by side. The search runs one at a time, because it uses one local model.
def answer_all(questions):
    with ThreadPoolExecutor(max_workers=5) as pool:
        found = [search(question) for question in list(pool.map(add_rails_words, questions))]
        return list(pool.map(write_answer, questions, found))


def points_at_right_section(sources, answers):
    return any(
        f"/{right['guide']}.html" in source["link"] and right["heading"] in source["title"].split(" > ")
        for source in sources
        for right in answers
    )


def report(name, rows):
    print(f"\n{name}: {sum(passed for _, passed, _ in rows)}/{len(rows)}")
    for question, passed, text in rows:
        if not passed:
            print(f"  ❌ {question}\n     {text[:300]}")


def main():
    covered = [row for row in QUESTIONS if row["set"] == "check"]
    replies = answer_all([row["question"] for row in covered] + NOT_COVERED_QUESTIONS)
    report("Answers that point at the right section", [
        (row["question"], points_at_right_section(sources, row["answers"]), text)
        for row, (text, sources) in zip(covered, replies)
    ])
    report("Says so when the guides don't cover it", [
        (question, text == NOT_COVERED, text)
        for question, (text, _) in zip(NOT_COVERED_QUESTIONS, replies[len(covered):])
    ])


if __name__ == "__main__":
    main()
