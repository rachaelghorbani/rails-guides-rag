import re
from pathlib import Path

from links import add_id, github_id, link

GUIDES_DIR = Path(__file__).parent / "data" / "guides"
MAX_CHARS = 1200


# Cut one guide into sections, one for each heading. Each section remembers the headings above it.
def split_guide(text, guide):
    sections = []
    headings = {}
    used_ids = {}
    lines = []
    in_code = False

    def finish():
        body = "\n".join(lines).strip()
        if body and headings:
            path = " > ".join(heading["title"] for heading in headings.values())
            sections.append({"guide": guide, "path": path, "text": body, "heading": list(headings.values())[-1]})
        lines.clear()

    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            in_code = not in_code

        level, title = None, None
        if not in_code:
            hashes = re.match(r"(#{1,6}) +(.+)", line)
            if hashes:
                level, title = len(hashes[1]), hashes[2]
            elif lines and lines[-1].strip() and re.fullmatch(r"={3,}|-{3,}", line.strip()):
                # The guides also write a heading as a line of text with === or --- under it.
                level, title = (1 if line.strip()[0] == "=" else 2), lines.pop()

        if level is None:
            lines.append(line)
            continue
        finish()
        headings = {depth: heading for depth, heading in headings.items() if depth < level}
        headings[level] = {"title": title.strip()}
        if guide == "strong_migrations":
            headings[level]["id"] = github_id(title.strip(), used_ids)
        elif 2 <= level <= 5:
            add_id([heading for depth, heading in headings.items() if depth > 1], used_ids)

    finish()
    # A later heading can change an earlier one's id, so make the links at the end.
    for section in sections:
        section["link"] = link(guide, section.pop("heading"))
    return sections


# The search model only reads the start of a long text, so cut long sections between paragraphs.
def split_long(section):
    pieces = [""]
    for paragraph in re.split(r"\n\s*\n", section["text"]):
        if pieces[-1] and len(pieces[-1]) + len(paragraph) > MAX_CHARS:
            pieces.append("")
        pieces[-1] = f"{pieces[-1]}\n\n{paragraph}".strip("\n")
    return [{**section, "text": piece} for piece in pieces]


# Release notes describe old versions of Rails, so they could give an outdated answer.
def split_all():
    return [
        piece
        for path in sorted(GUIDES_DIR.glob("*.md"))
        if not path.stem.endswith("release_notes")
        for section in split_guide(path.read_text(), path.stem)
        for piece in split_long(section)
    ]


if __name__ == "__main__":
    sections = split_all()
    sizes = sorted(len(section["text"]) for section in sections)
    print(f"{len(sections)} pieces from {len({s['guide'] for s in sections})} guides")
    print(f"Characters per piece: middle {sizes[len(sizes) // 2]}, biggest {sizes[-1]}")
