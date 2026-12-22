import unittest
from word_loader import load_words, load_answers


class TestWordLoader(unittest.TestCase):

    def test_word_lengths(self):
        for length in range(5, 11):
            words = load_words(length)
            self.assertTrue(all(len(word) == length for word in words))

    def test_no_duplicates(self):
        for length in range(5, 11):
            words = load_words(length)
            self.assertEqual(len(words), len(set(words)))

    def test_valid_characters(self):
        for length in range(5, 11):
            words = load_words(length)

            self.assertTrue(all(
                word.isalpha() and word.isascii() and word.islower()
                for word in words
            ))

    def test_non_empty_lists(self):
        for length in range(5, 11):
            self.assertGreater(len(load_words(length)), 0)

    def test_invalid_length(self):
        for length in [0, 4, 11, 20]:
            with self.assertRaises(ValueError):
                load_words(length)

    def test_answer_subset(self):
        for length in range(5, 11):
            words = set(load_words(length))
            answers = set(load_answers(length))

            self.assertTrue(answers.issubset(words))

    def test_answer_list_size(self):
        for length in range(5, 11):
            words = load_words(length)
            answers = load_answers(length)

            self.assertGreater(len(answers), 0)
            self.assertLess(len(answers), len(words))

    def test_answer_word_lengths(self):
        for length in range(5, 11):
            answers = load_answers(length)

            self.assertTrue(all(
                len(word) == length for word in answers
            ))

    def test_answer_no_duplicates(self):
        for length in range(5, 11):
            answers = load_answers(length)

            self.assertEqual(len(answers), len(set(answers)))

    def test_invalid_answer_length(self):
        for length in [0, 4, 11, 20]:
            with self.assertRaises(ValueError):
                load_answers(length)


if __name__ == "__main__":
    unittest.main()