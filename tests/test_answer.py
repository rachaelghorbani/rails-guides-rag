import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import answer


def text(words, *links):
    citations = [SimpleNamespace(source=link, title=link.upper()) for link in links]
    return SimpleNamespace(type="text", text=words, citations=citations)


class AnswerTest(unittest.TestCase):
    def test_each_source_is_numbered_once(self):
        words, sources = answer.add_sources([text("One.", "a"), text(" Two.", "b", "b"), text(" Three.", "a")])
        self.assertEqual(words, "One. [1] Two. [2] Three. [1]")
        self.assertEqual([source["link"] for source in sources], ["a", "b"])

    def test_an_answer_without_a_source_is_not_shown(self):
        claude = Mock()
        claude.messages.create.return_value = SimpleNamespace(stop_reason="end_turn", content=[text("From memory.")])
        with patch("answer.client", claude):
            self.assertEqual(answer.write_answer("Anything?", []), (answer.NOT_COVERED, []))
