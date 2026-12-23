#tests/test_word_loader.py

import unittest
from word_loader import load_words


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


if __name__ == "__main__":
    unittest.main()