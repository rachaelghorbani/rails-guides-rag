import os
import sys
from functools import cache

import psycopg
from psycopg.rows import dict_row
from sentence_transformers import SentenceTransformer
from transformers.utils import logging

from translate import add_rails_words

DATABASE_URL = os.environ.get("DATABASE_URL", "dbname=rails_guides")
MODEL_NAME = "BAAI/bge-small-en-v1.5"
# This model was trained to expect this line before a question, but not before a section.
QUESTION_PREFIX = "Represent this sentence for searching relevant passages: "

logging.disable_progress_bar()


@cache
def model():
    try:
        # Use the copy on this computer, without checking online for a newer one.
        return SentenceTransformer(MODEL_NAME, local_files_only=True)
    except OSError:
        return SentenceTransformer(MODEL_NAME)


# Turn each text into 384 numbers. Texts with similar meanings get similar numbers.
def embed(texts):
    return [str(numbers.tolist()) for numbers in model().encode(texts, normalize_embeddings=True)]


def search(question, limit=5):
    [embedding] = embed([QUESTION_PREFIX + question])
    # <=> is pgvector's distance between two meanings: smaller is closer.
    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
        return conn.execute(
            "select guide, path, link, body, 1 - (embedding <=> %s::vector) as score from sections order by embedding <=> %s::vector limit %s",
            (embedding, embedding, limit),
        ).fetchall()


if __name__ == "__main__":
    question = add_rails_words(" ".join(sys.argv[1:]))
    print(f"Searching for: {question}")
    for result in search(question):
        print(f"{result['score']:.2f}  {result['path']}")
