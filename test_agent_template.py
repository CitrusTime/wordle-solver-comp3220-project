import unittest
from agent_template import WordleAgent, get_feedback, filter_candidates

WORDS5 = ["crane", "slate", "irate", "trace", "grape", "crate", "abide", "speed"]
WORDS7 = ["balloon", "cabbage", "lantern", "ancient", "network", "factory"]


# ---- Dummy agents: stand-ins for Kira / Jevaughn / Alonzo ----
class DummyAgent(WordleAgent):
    """Always picks the first remaining candidate."""
    def choose_guess(self, candidates, history):
        return candidates[0]


class BadAgent(WordleAgent):
    """Always returns a word that is not in the list."""
    def choose_guess(self, candidates, history):
        return "zzzzz"


class RepeatAgent(WordleAgent):
    """Keeps guessing the same word."""
    def choose_guess(self, candidates, history):
        return "crane"


class FeedbackTests(unittest.TestCase):
    def test_all_green(self):
        self.assertEqual(get_feedback("crane", "crane"), "GGGGG")

    def test_all_gray(self):
        self.assertEqual(get_feedback("crane", "bumpy"), "BBBBB")

    def test_duplicate_guess_letter_single_in_secret(self):
        # secret has one 'e'; only first non-green 'e' is yellow
        self.assertEqual(get_feedback("speed", "abide"), "BBYBY")

    def test_duplicate_letters_extra_is_gray(self):
        self.assertEqual(get_feedback("llama", "label"), "GYYBB")

    def test_green_takes_priority_over_yellow(self):
        self.assertEqual(get_feedback("geese", "those"), "BBBGG")

    def test_filter_keeps_secret(self):
        fb = get_feedback("slate", "crate")
        self.assertIn("crate", filter_candidates(WORDS5, "slate", fb))


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.agent = DummyAgent(WORDS5, WORDS5, 5)

    def test_cases(self):
        v = self.agent.validate
        self.assertEqual(v(""), "Empty input")
        self.assertEqual(v("   "), "Empty input")
        self.assertEqual(v("cr4ne"), "Letters only")
        self.assertEqual(v("cran"), "Wrong length")
        self.assertEqual(v("cranes"), "Wrong length")
        self.assertEqual(v("zzzzz"), "Not in word list")

    def test_case_and_whitespace_normalized(self):
        self.assertIsNone(self.agent.validate("  CRANE "))

    def test_already_guessed(self):
        self.agent.update("crane", get_feedback("crane", "slate"))
        self.assertEqual(self.agent.validate("crane"), "Already guessed")


class PlayTests(unittest.TestCase):
    def test_dummy_solves_every_word(self):
        agent = DummyAgent(WORDS5, WORDS5, 5)
        for secret in WORDS5:
            r = agent.play(secret)
            self.assertTrue(r["solved"], secret)
            self.assertLessEqual(r["guesses"], 6)

    def test_candidates_never_increase(self):
        agent = DummyAgent(WORDS5, WORDS5, 5)
        counts = agent.play("crate")["candidate_counts"]
        self.assertEqual(counts, sorted(counts, reverse=True))
        self.assertEqual(counts[-1], 1)

    def test_works_for_other_lengths(self):
        agent = DummyAgent(WORDS7, WORDS7, 7)
        self.assertTrue(agent.play("network")["solved"])

    def test_reset_between_games(self):
        agent = DummyAgent(WORDS5, WORDS5, 5)
        agent.play("crate")
        r = agent.play("slate")
        self.assertEqual(len(agent.history), r["guesses"])

    def test_invalid_agent_guess_raises(self):
        with self.assertRaises(ValueError):
            BadAgent(WORDS5, WORDS5, 5).play("crate")

    def test_repeated_guess_raises(self):
        agent = RepeatAgent(WORDS5, WORDS5, 5)
        with self.assertRaises(ValueError):
            agent.play("slate")


if __name__ == "__main__":
    unittest.main(verbosity=2)