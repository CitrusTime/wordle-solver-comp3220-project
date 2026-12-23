#tests/test_agent_template.py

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

    def test_secret_is_normalized(self):
        agent = DummyAgent(WORDS5, WORDS5, 5)
        self.assertTrue(agent.play("  CRATE ")["solved"])

    def test_secret_not_in_answers_raises(self):
        agent = DummyAgent(WORDS5, WORDS5, 5)
        with self.assertRaises(ValueError):
            agent.play("zzzzz")


class ModeTests(unittest.TestCase):
    # ---- Automatic mode: step() ----
    def test_step_plays_one_move(self):
        agent = DummyAgent(WORDS5, WORDS5, 5)
        r = agent.step("crate")
        self.assertEqual(r["guess"], "crane")
        self.assertEqual(r["feedback"], get_feedback("crane", "crate"))
        self.assertEqual(r["turn"], 1)
        self.assertFalse(r["solved"])
        self.assertEqual(r["candidates_left"], len(agent.candidates))

    def test_step_until_solved(self):
        agent = DummyAgent(WORDS5, WORDS5, 5)
        r = agent.step("crate")
        while not r["solved"] and r["turn"] < 6:
            r = agent.step("crate")
        self.assertTrue(r["solved"])
        self.assertLessEqual(r["turn"], 6)

    def test_step_matches_play(self):
        for secret in WORDS5:
            a = DummyAgent(WORDS5, WORDS5, 5)
            b = DummyAgent(WORDS5, WORDS5, 5)
            a.play(secret)
            r = b.step(secret)
            while not r["solved"]:
                r = b.step(secret)
            self.assertEqual(a.history, b.history)

    def test_step_keeps_state_until_reset(self):
        agent = DummyAgent(WORDS5, WORDS5, 5)
        agent.step("crate")
        agent.step("crate")
        self.assertEqual(len(agent.history), 2)
        agent.reset()
        self.assertEqual(agent.history, [])
        self.assertEqual(agent.step("slate")["turn"], 1)

    def test_step_normalizes_secret(self):
        agent = DummyAgent(WORDS5, WORDS5, 5)
        self.assertEqual(agent.step("  CRATE ")["feedback"], get_feedback("crane", "crate"))

    def test_step_invalid_agent_guess_raises(self):
        with self.assertRaises(ValueError):
            BadAgent(WORDS5, WORDS5, 5).step("crate")

    def test_step_secret_not_in_answers_raises(self):
        agent = DummyAgent(WORDS5, WORDS5, 5)
        agent.step("zzzzz")
        with self.assertRaises(ValueError):
            agent.step("zzzzz")

    # ---- Assistant mode: submit_guess() and get_suggestion() ----
    def test_get_suggestion_returns_valid_guess_and_count(self):
        agent = DummyAgent(WORDS5, WORDS5, 5)
        s = agent.get_suggestion()
        self.assertIn(s["guess"], agent.candidates)
        self.assertEqual(s["candidates_left"], len(WORDS5))

    def test_get_suggestion_does_not_change_state(self):
        agent = DummyAgent(WORDS5, WORDS5, 5)
        agent.get_suggestion()
        agent.get_suggestion()
        self.assertEqual(agent.history, [])
        self.assertEqual(len(agent.candidates), len(WORDS5))

    def test_submit_guess_updates_candidates(self):
        agent = DummyAgent(WORDS5, WORDS5, 5)
        r = agent.submit_guess("slate", "crate")
        self.assertEqual(r["feedback"], get_feedback("slate", "crate"))
        self.assertIn("crate", agent.candidates)
        self.assertEqual(r["candidates_left"], len(agent.candidates))
        self.assertEqual(agent.get_suggestion()["candidates_left"], len(agent.candidates))

    def test_submit_guess_win(self):
        agent = DummyAgent(WORDS5, WORDS5, 5)
        self.assertTrue(agent.submit_guess("crate", "crate")["solved"])

    def test_submit_guess_normalizes_input(self):
        agent = DummyAgent(WORDS5, WORDS5, 5)
        self.assertEqual(agent.submit_guess("  SLATE ", "crate")["guess"], "slate")

    def test_submit_guess_validation_messages(self):
        agent = DummyAgent(WORDS5, WORDS5, 5)
        cases = {"": "Empty input", "cr4ne": "Letters only", "cran": "Wrong length",
                 "zzzzz": "Not in word list"}
        for bad, message in cases.items():
            with self.assertRaises(ValueError) as ctx:
                agent.submit_guess(bad, "crate")
            self.assertEqual(str(ctx.exception), message)
        agent.submit_guess("slate", "crate")
        with self.assertRaises(ValueError) as ctx:
            agent.submit_guess("slate", "crate")
        self.assertEqual(str(ctx.exception), "Already guessed")

    def test_get_suggestion_with_no_candidates_raises(self):
        agent = DummyAgent(WORDS5, WORDS5, 5)
        agent.step("zzzzz")
        with self.assertRaises(ValueError):
            agent.get_suggestion()

    def test_get_suggestion_invalid_agent_guess_raises(self):
        with self.assertRaises(ValueError):
            BadAgent(WORDS5, WORDS5, 5).get_suggestion()


if __name__ == "__main__":
    unittest.main(verbosity=2)
