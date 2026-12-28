"""Unit tests for the offline translator. Run: python3 -m unittest -v"""

import unittest

from translator import OfflineTranslator


class TestOfflineTranslator(unittest.TestCase):
    def setUp(self):
        self.t = OfflineTranslator()

    def test_phrase_en_to_ur(self):
        r = self.t.translate("I need water", "en->ur")
        self.assertEqual(r.method, "phrase")
        self.assertEqual(r.translated, "مجھے پانی چاہیے")

    def test_phrase_ur_to_en(self):
        r = self.t.translate("امتحان کل ہے", "ur->en")
        self.assertEqual(r.method, "phrase")
        self.assertEqual(r.translated, "the exam is tomorrow")

    def test_auto_direction(self):
        self.assertEqual(self.t.translate("Hello").direction, "en->ur")
        self.assertEqual(self.t.translate("شکریہ").direction, "ur->en")

    def test_unknown_words_marked_not_invented(self):
        r = self.t.translate("quantum flux capacitor", "en->ur")
        self.assertEqual(r.method, "word-fallback")
        self.assertIn("quantum", r.unknown_words)
        self.assertIn("[?quantum]", r.translated)

    def test_empty_input(self):
        r = self.t.translate("   ")
        self.assertEqual(r.method, "empty")
        self.assertEqual(r.translated, "")

    def test_punctuation_and_case_insensitive_phrase(self):
        r = self.t.translate("HOW ARE YOU?!", "en->ur")
        self.assertEqual(r.method, "phrase")


if __name__ == "__main__":
    unittest.main()
