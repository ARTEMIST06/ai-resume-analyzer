"""Unit tests for the analysis core. Run: python -m unittest discover -s tests"""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from analyzer import analyze, extract_keywords, find_skills  # noqa: E402


class TestFindSkills(unittest.TestCase):
    def test_aliases_map_to_canonical_skill(self):
        self.assertIn("SQL", find_skills("I use PostgreSQL daily"))
        self.assertIn("Node.js", find_skills("built services with nodejs"))

    def test_word_boundaries_avoid_false_positives(self):
        # "going" must not count as the Go language, "javascript" not Java.
        skills = find_skills("I am going to learn JavaScript")
        self.assertNotIn("Go", skills)
        self.assertNotIn("Java", skills)
        self.assertIn("JavaScript", skills)

    def test_symbol_skills(self):
        skills = find_skills("Experience with C++ and C#")
        self.assertIn("C++", skills)
        self.assertIn("C#", skills)


class TestKeywords(unittest.TestCase):
    def test_stop_words_removed_and_frequency_ordered(self):
        keywords = extract_keywords("python python flask and the python api")
        self.assertEqual(keywords[0], "python")
        self.assertNotIn("the", keywords)
        self.assertNotIn("and", keywords)


class TestAnalyze(unittest.TestCase):
    def test_perfect_match_scores_high(self):
        text = "Python Flask Docker AWS Git REST APIs PostgreSQL"
        result = analyze(text, text)
        self.assertGreaterEqual(result.score, 90)
        self.assertEqual(result.missing_skills, [])

    def test_missing_skills_reported(self):
        result = analyze(
            "Python developer using Flask and Git.",
            "Need Python, Flask, Kubernetes and Docker experience.",
        )
        self.assertIn("Kubernetes", result.missing_skills)
        self.assertIn("Docker", result.missing_skills)
        self.assertIn("Python", result.matched_skills)
        self.assertTrue(0 < result.score < 100)

    def test_no_overlap_scores_low(self):
        result = analyze(
            "Chef skilled in French cuisine and baking.",
            "Need Kubernetes, Docker, AWS and Terraform engineers.",
        )
        self.assertLess(result.score, 30)

    def test_empty_input_raises(self):
        with self.assertRaises(ValueError):
            analyze("", "some job")
        with self.assertRaises(ValueError):
            analyze("some resume", "   ")


if __name__ == "__main__":
    unittest.main()
