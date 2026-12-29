import unittest

from links import heading_id
from split import split_guide


class LinksTest(unittest.TestCase):
    def test_headings_become_ids_like_on_the_guides_site(self):
        self.assertEqual(heading_id("`has_many :through`"), "has-many-through")
        self.assertEqual(heading_id("What is a Job?"), "what-is-a-job-questionmark")
        self.assertEqual(heading_id("Methods Added by [`has_one`](#has-one)"), "methods-added-by-has-one")
        self.assertEqual(heading_id("Index View &amp; Partial"), "index-view-partial")

    def test_matching_headings_get_the_parent_in_front(self):
        guide = "# Guide\n\n## Cats\n\n### Food\n\nFish.\n\n## Dogs\n\n### Food\n\nBones.\n"
        links = [section["link"].split("#")[1] for section in split_guide(guide, "pets")]
        self.assertEqual(links, ["cats-food", "dogs-food"])
