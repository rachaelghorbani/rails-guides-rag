from pathlib import Path

import psycopg

from search import DATABASE_URL, embed
from split import split_all

SCHEMA = (Path(__file__).parent / "sql" / "schema.sql").read_text()


def main():
    sections = split_all()
    embeddings = embed([f"{section['path']}\n\n{section['text']}" for section in sections])
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute(SCHEMA)
        conn.cursor().executemany(
            "insert into sections (guide, path, link, body, embedding) values (%s, %s, %s, %s, %s)",
            [(s["guide"], s["path"], s["link"], s["text"], e) for s, e in zip(sections, embeddings)],
        )
    print(f"Indexed {len(sections)} pieces")


if __name__ == "__main__":
    main()
