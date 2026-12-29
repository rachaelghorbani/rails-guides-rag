import unittest

from split import MAX_CHARS, split_guide, split_long

GUIDE = """Validations
===========

Intro.

Helpers
-------

### `presence`

Checks for a value.

```ruby
# This is a comment, not a heading
validates :name, presence: true
```

Callbacks
---------

Run code later.
"""


class SplitTest(unittest.TestCase):
    def setUp(self):
        self.sections = split_guide(GUIDE, "validations")

    def test_each_section_knows_the_headings_above_it(self):
        paths = [section["path"] for section in self.sections]
        self.assertEqual(paths, ["Validations", "Validations > Helpers > `presence`", "Validations > Callbacks"])

    def test_a_comment_in_code_is_not_a_heading(self):
        self.assertIn("# This is a comment", self.sections[1]["text"])
        self.assertIn("presence: true", self.sections[1]["text"])

    def test_long_sections_are_cut_without_losing_text(self):
        paragraphs = [f"{number} " + "word " * 60 for number in range(10)]
        section = {"guide": "a", "path": "A", "text": "\n\n".join(paragraphs)}
        pieces = split_long(section)
        self.assertGreater(len(pieces), 1)
        self.assertTrue(all(len(piece["text"]) <= MAX_CHARS + 2 for piece in pieces))
        self.assertEqual("\n\n".join(piece["text"] for piece in pieces), section["text"])


if __name__ == "__main__":
    unittest.main()
