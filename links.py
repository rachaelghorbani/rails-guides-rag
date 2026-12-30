import html
import re

GUIDES_URL = "https://guides.rubyonrails.org/v8.1"
STRONG_MIGRATIONS_URL = "https://github.com/ankane/strong_migrations/blob/v3.0.0/README.md"


# The guides website turns a heading into the end of its link. These two functions follow its code,
# rails_guides/markdown.rb, so the links open at the right section.
def heading_id(title):
    # A heading can hold a link, like [`has_one`](#has-one), or a code like &amp;. Keep only the words.
    title = html.unescape(re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", title))
    text = title.lower().replace("?", "-questionmark").replace("!", "-bang").replace("[]", "-squarebrackets")
    text = re.sub(r"""[\\/`*_{}\[\]()#+\-.!:,;|&<>^~='"]+""", " ", text)
    return "-".join(text.split())


# When two headings match, the site adds the parent heading in front of both.
def add_id(headings, used):
    heading = headings[-1]
    new_id = heading_id(heading["title"])
    if new_id in used:
        earlier = used[new_id]
        if len(earlier) > 1:
            del used[new_id]
            earlier[-1]["id"] = f"{earlier[-2]['id']}-{new_id}"
            used[earlier[-1]["id"]] = earlier
        if len(headings) > 1:
            new_id = f"{headings[-2]['id']}-{new_id}"
    heading["id"] = new_id
    used[new_id] = headings


# GitHub makes its links differently. When headings match, it numbers them: bad, bad-1, bad-2.
def github_id(title, used):
    new_id = re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")
    count = used.get(new_id, 0)
    used[new_id] = count + 1
    return f"{new_id}-{count}" if count else new_id


def link(guide, heading):
    page = STRONG_MIGRATIONS_URL if guide == "strong_migrations" else f"{GUIDES_URL}/{guide}.html"
    return page + (f"#{heading['id']}" if "id" in heading else "")
