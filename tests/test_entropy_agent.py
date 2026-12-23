#tests/test_entropy_agent.py

import unittest

from agents.entropy_agent import (EntropyAgent, calculate_weighted_entropy,
                                  compute_ngram_priors, encode, fast_entropy)
from word_loader import load_words


class TestEntropyAgent(unittest.TestCase):

    def setUp(self):
        self.words = ["slate", "crate", "irate", "trace", "grape", "speed"]
        self.agent = EntropyAgent(self.words, self.words, 5)

    def test_valid_guess(self):
        self.assertIn(self.agent.choose_guess(self.words, []), self.words)

    def test_empty_candidates(self):
        with self.assertRaises(ValueError):
            self.agent.choose_guess([], [])

    def test_single_candidate(self):
        self.assertEqual(self.agent.choose_guess(["crate"], []), "crate")

    def test_solves_every_word(self):
        for secret in self.words:
            with self.subTest(secret=secret):
                self.assertTrue(self.agent.play(secret)["solved"])

    def test_same_result_each_time(self):
        other = EntropyAgent(self.words, self.words, 5)
        self.assertEqual(self.agent.play("crate"), other.play("crate"))

    def test_entropy_of_even_split(self):
        # "crane" gives two different patterns, each 50% likely: 1 bit
        probs = {"crane": 0.5, "bumpy": 0.5}
        self.assertAlmostEqual(calculate_weighted_entropy("crane", probs), 1.0)

    def test_fast_entropy_matches_original(self):
        probs = {word: 1 / len(self.words) for word in self.words}
        secrets = encode(list(probs))
        weights = list(probs.values())
        for guess in self.words + ["eerie", "llama"]:  # repeated letters
            with self.subTest(guess=guess):
                self.assertAlmostEqual(
                    fast_entropy(encode([guess])[0], secrets, weights),
                    calculate_weighted_entropy(guess, probs))

    def test_priors_are_between_0_and_1(self):
        priors = compute_ngram_priors(self.words)
        self.assertEqual(set(priors), set(self.words))
        self.assertTrue(all(0 < p < 1 for p in priors.values()))

    def test_all_word_lengths(self):
        for length in range(5, 11):
            with self.subTest(length=length):
                words = load_words(length)[:100]  # small sample keeps it quick
                agent = EntropyAgent(words, words, length)
                self.assertIn(agent.choose_guess(words, []), words)


if __name__ == "__main__":
    unittest.main()
