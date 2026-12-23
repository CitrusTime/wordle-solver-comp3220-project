#tests/test_entropy_agent.py
import unittest

from agents.frequency_agent import (FrequencyAgent,get_letter_frequency,
    word_heuristic_score,
    select_word
)
from agent_template import get_feedback
from word_loader import load_words


class TestFrequencyAgent(unittest.TestCase):

    def setUp(self):
        self.words = ["slate", "crate", "irate",
                      "trace", "grape", "speed"]

        self.agent = FrequencyAgent(self.words, self.words, 5)

    def test_valid_guess(self):
        guess = self.agent.choose_guess(self.words, [])
        self.assertIn(guess, self.words)

    def test_empty_candidates(self):
        with self.assertRaises(ValueError):
            self.agent.choose_guess([], [])

    def test_single_candidate(self):
        guess = self.agent.choose_guess(["crate"], [])
        self.assertEqual(guess, "crate")

    def test_letter_frequency(self):
        frequencies = get_letter_frequency(["speed", "slate"])

        self.assertEqual(frequencies["e"], 2)
        self.assertEqual(frequencies["s"], 2)
        self.assertEqual(frequencies["p"], 1)

    def test_word_heuristic_score(self):
        words = ["slate", "crate", "crane", "speed"]
        scores = word_heuristic_score(words)

        self.assertEqual(scores["crate"], 13)
        self.assertEqual(scores["slate"], 12)
        self.assertEqual(scores["speed"], 8)

    def test_highest_heuristic_selection(self):
        words = ["slate", "crate", "crane", "speed"]
        self.assertEqual(select_word(words), "crate")

    def test_alphabetical_tie_breaking(self):
        words = ["stale", "slate"]
        self.assertEqual(select_word(words), "slate")

    def test_all_word_lengths(self):
        for length in range(5, 11):
            with self.subTest(length=length):
                words = load_words(length)
                agent = FrequencyAgent(words, words, length)

                guess = agent.choose_guess(agent.candidates, [])

                self.assertIn(guess, words)
                self.assertEqual(len(guess), length)

    def test_candidate_filtering(self):
        feedback = get_feedback("slate", "crate")
        self.agent.update("slate", feedback)

        self.assertEqual(self.agent.candidates, ["crate", "irate"])

    def test_solve_game(self):
        result = self.agent.play("crate")

        self.assertTrue(result["solved"])
        self.assertLessEqual(result["guesses"], 6)


if __name__ == "__main__":
    unittest.main()