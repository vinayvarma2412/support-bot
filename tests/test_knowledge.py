import unittest

from model_config import PROJECT_FOLDER
from support_bot.knowledge import find_passage


KNOWLEDGE_FOLDER = PROJECT_FOLDER / "examples" / "least-count-rush" / "knowledge"


class KnowledgeSearchTest(unittest.TestCase):
    def test_spelling_mistakes_still_match_relevant_sections(self):
        cases = (
            ("When am I elminated?", {"Elimination", "Tournament setup, leaving, and winning"}),
            ("When am I elminated in a tournment?", {"Elimination", "Tournament setup, leaving, and winning"}),
            ("What is the wrong show penatly?", {"Declaring and wrong-show penalty"}),
            ("Can I skip drawng if I discrd the same rank?", {"Taking a turn and skipping the draw"}),
            ("What is a jokr worth?", {"Card values and hand scoring", "Revealed Joker and wild cards"}),
            ("Do my poitns reset after each round?", {"Scoring across rounds"}),
        )
        for question, expected_sections in cases:
            with self.subTest(question=question):
                passage = find_passage(question, KNOWLEDGE_FOLDER)
                self.assertIsNotNone(passage)
                self.assertIn(passage.section, expected_sections)

    def test_synonyms_and_different_phrasing_match_relevant_sections(self):
        cases = (
            ("How do I quit a tournament?", "Tournament setup, leaving, and winning"),
            ("What happens if I throw two Kings?", "Taking a turn and skipping the draw"),
            ("When can I show my cards?", "Declaring and wrong-show penalty"),
            ("What if two people have the same score?", "Tied scores and zero-score declarations"),
            ("How many decks for 4 friends?", "Players, decks, and dealing"),
        )
        for question, expected_section in cases:
            with self.subTest(question=question):
                passage = find_passage(question, KNOWLEDGE_FOLDER)
                self.assertIsNotNone(passage)
                self.assertEqual(passage.section, expected_section)

    def test_unrelated_questions_still_return_none(self):
        for question in (
            "How do I change my profile picture?",
            "How do I delete my account?",
            "What is the weather today?",
        ):
            with self.subTest(question=question):
                self.assertIsNone(find_passage(question, KNOWLEDGE_FOLDER))
