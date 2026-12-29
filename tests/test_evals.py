import unittest

from evals.run import QUESTIONS, first_right
from split import GUIDES_DIR, split_all

RIGHT = [{"guide": "routing", "heading": "Redirection"}]


class EvalsTest(unittest.TestCase):
    def test_the_place_of_the_first_right_result(self):
        wrong_guide = {"guide": "security", "path": "Security > Redirection"}
        below = {"guide": "routing", "path": "Routing > Redirection > Details"}
        self.assertEqual(first_right([wrong_guide, below], RIGHT), 2)
        self.assertIsNone(first_right([wrong_guide], RIGHT))

    @unittest.skipUnless(GUIDES_DIR.is_dir(), "run download.py first")
    def test_every_right_answer_exists_in_the_guides(self):
        known = {(piece["guide"], heading) for piece in split_all() for heading in piece["path"].split(" > ")}
        missing = [answer for row in QUESTIONS for answer in row["answers"] if (answer["guide"], answer["heading"]) not in known]
        self.assertEqual(missing, [])
