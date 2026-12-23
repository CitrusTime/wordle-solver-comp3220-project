#tests/test_random_agent.py

import unittest

from agents.random_agent import RandomAgent
from agent_template import get_feedback
from word_loader import load_words


class TestRandomAgent(unittest.TestCase):

    def setUp(self):
        self.words = ["slate", "crate", "irate", 
                      "trace", "grape", "speed"]

        self.agent = RandomAgent(self.words, self.words, 5)

    def test_valid_guess(self):
        guess = self.agent.choose_guess(self.words, [])
        self.assertIn(guess, self.words)

    def test_empty_candidates(self):
        with self.assertRaises(ValueError):
            self.agent.choose_guess([], [])

    def test_single_candidate(self):
        guess = self.agent.choose_guess(["crate"], [])
        self.assertEqual(guess, "crate")

    def test_all_word_lengths(self):
        for length in range(5, 11):
            with self.subTest(length=length):
                words = load_words(length)
                agent = RandomAgent(words, words, length)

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