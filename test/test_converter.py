import unittest
import sys
import os

# Ensure the parent directory is in the path for testing the local package
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from moore_num.converter import convert_to_text, text_to_num

class TestMooreConverter(unittest.TestCase):

    def test_units(self):
        cases = {
            0: "zaalem",
            1: "ye",
            2: "yiibu",
            5: "nu",
            10: "piiga"
        }
        for n, text in cases.items():
            self.assertEqual(convert_to_text(n), text)
            self.assertEqual(text_to_num(text), n)

    def test_tens(self):
        cases = {
            20: "pisi",
            21: "pisi la a ye",
            45: "pis-naase la a nu"
        }
        for n, text in cases.items():
            self.assertEqual(convert_to_text(n), text)
            self.assertEqual(text_to_num(text), n)

    def test_hundreds(self):
        cases = {
            100: "koabga",
            101: "koabg la a ye",
            200: "kobsi",
            300: "kobs-tã",
            500: "kobs-nu"
        }
        for n, text in cases.items():
            self.assertEqual(convert_to_text(n), text)
            self.assertEqual(text_to_num(text), n)

    def test_thousands(self):
        cases = {
            1000: "tusri",
            1001: "tusr la a ye",
            1100: "tusr la koabga",
            1999: "tusr la kobs-wɛ la pis-wɛ la a wɛ",
            2000: "tus a yi",
            2001: "tus a yi la a ye",
            10000: "tus piiga",
            145500: "tus koabga la tus pis-naase la tus a nu la kobs-nu",
            40006: "tus pis-naase la a yoobe",
            46000: "tus pis-naase la tus a yoobe",
            830000: "tus kobs-nii la tus pis-tã",
            800030: "tus kobs-nii la pis-tã"
        }
        for n, text in cases.items():
            self.assertEqual(convert_to_text(n), text)
            self.assertEqual(text_to_num(text), n)

    def test_large_numbers(self):
        """Plain number conversion for millions and billions."""
        cases = {
            1_000_000:       "milyõ a ye",
            2_000_000:       "milyõ a yiibu",
            5_000_000:       "milyõ a nu",
            10_000_000:      "milyõ piiga",
            46_000_000:      "milyõ pis-naase la milyõ a yoobe",
            40_000_006:      "milyõ pis-naase la a yoobe",
            1_000_000_000:   "milyar a ye",
            2_000_000_000:   "milyar a yiibu",
        }
        for n, text in cases.items():
            with self.subTest(n=n):
                self.assertEqual(convert_to_text(n), text)
                self.assertEqual(text_to_num(text), n)

    def test_money_small(self):
        """Money amounts below 1 million (5-wakir scale)."""
        cases = {
            0:   "zaalem",
            1:   "tãmb a ye",
            3:   "tãmb a tãabo",
            5:   "ye",
            7:   "ye la tãmb a yiibu",
            24:  "naase la tãmb a naase",
            100: "pisi",
            102: "pisi la tãmb a yiibu",
        }
        for n, text in cases.items():
            with self.subTest(n=n):
                self.assertEqual(convert_to_text(n, is_money=True), text)
                self.assertEqual(text_to_num(text, is_money=True), n)

    def test_money_large(self):
        """Money amounts at or above 1 million (absolute CFA scale)."""
        cases = {
            1_000_000:   "milyõ a ye",
            2_000_000:   "milyõ a yiibu",
            5_000_000:   "milyõ a nu",
            1_000_000_000: "milyar a ye",
            2_000_000_000: "milyar a yiibu",
        }
        for n, text in cases.items():
            with self.subTest(n=n):
                self.assertEqual(convert_to_text(n, is_money=True), text)
                self.assertEqual(text_to_num(text, is_money=True), n)

    def test_money_mixed(self):
        """Money amounts combining an absolute million part with a wakir/franc sub-part."""
        cases = {
            1_000_100:   "milyõ a ye la pisi",        # 1M + 100 FCFA (20 wakirs)
            1_000_005:   "milyõ a ye la ye",           # 1M + 5 FCFA (1 wakir)
            1_000_007:   "milyõ a ye la ye la tãmb a yiibu",  # 1M + 7 FCFA (1 wakir + 2 francs)
        }
        for n, text in cases.items():
            with self.subTest(n=n):
                self.assertEqual(convert_to_text(n, is_money=True), text)
                self.assertEqual(text_to_num(text, is_money=True), n)

    def test_negative(self):
        cases = {
            (-5, False):        "- nu",
            (-46000, False):    "- tus pis-naase la tus a yoobe",
            (-7, True):         "- ye la tãmb a yiibu",
            (-1_000_005, True): "- milyõ a ye la ye",
        }
        for (n, is_money), text in cases.items():
            with self.subTest(n=n, is_money=is_money):
                self.assertEqual(convert_to_text(n, is_money=is_money), text)
                self.assertEqual(text_to_num(text, is_money=is_money), n)

    def test_unknown_words(self):
        for text in ["bonjour", "pisi la a bonjour", "kobs-xyz", "", "la a", "tus a yi la 3"]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    text_to_num(text)
        with self.assertRaises(ValueError):
            text_to_num("ye la tãmb a bonjour", is_money=True)

    def test_missing_money_amount(self):
        for text in ("", " \t\n", "-", "- "):
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    text_to_num(text, is_money=True)

    def test_round_trip(self):
        """Every number must read back to itself, in plain and money mode."""
        import random
        rng = random.Random(0)
        numbers = list(range(0, 200_001)) + [rng.randrange(10**12) for _ in range(20_000)]
        for is_money in (False, True):
            for n in numbers:
                text = convert_to_text(n, is_money=is_money)
                if text_to_num(text, is_money=is_money) != n:
                    self.fail(f"{n} (money={is_money}) -> {text!r} -> {text_to_num(text, is_money=is_money)}")

if __name__ == '__main__':
    unittest.main()
