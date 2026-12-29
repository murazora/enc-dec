"""Regression tests for the public enc_dec API. Run with python -m unittest."""

import unittest
from datetime import datetime
from unittest.mock import patch

from enc_dec import enc_dec


class EncDecTests(unittest.TestCase):
    def test_round_trip_between_instances(self):
        for seed in (123, -123):
            for text in ("Hello", "Hello world", "Hello!", "A\tB", "中文😀", ""):
                with self.subTest(text=text, seed=seed):
                    sender = enc_dec()
                    encoded = sender.mainc(sender.enc, text, seed)
                    self.assertEqual(sender.seed, seed)
                    receiver = enc_dec()
                    self.assertEqual(receiver.mainc(receiver.dec, encoded, seed), text)

    def test_auto_seed_works_at_the_start_of_a_minute(self):
        with patch("datetime.datetime") as clock:
            clock.now.return_value = datetime(2026, 1, 1, 12, 30, 0)
            sender = enc_dec()
            encoded = sender.mainc("1", "Hello world", None)
        self.assertIsInstance(sender.seed, int)
        self.assertNotEqual(sender.seed, 0)
        self.assertEqual(enc_dec().mainc("2", encoded, sender.seed), "Hello world")

    def test_v1_0_0_examples(self):
        # Use the seed stored by the old sender, including after sign changes.
        for encoded, seed, plain in (
            ("qmogI", 123, "Hello"),
            ("mkicG", -123, "Hello"),
            ("fmuqx#qmogI", 123, "Hello world"),
            ("eec", "23", "abc"),
            ("cba", 0, "abc"),
        ):
            with self.subTest(seed=seed, plain=plain):
                self.assertEqual(enc_dec().mainc("2", encoded, seed), plain)
                self.assertEqual(enc_dec().mainc("1", plain, seed), encoded)

    def test_unicode_boundaries_round_trip_as_utf8(self):
        text = "\x00\x01\t\n\ud7fe\ud7ff\ue000\ue001\U0010fffe\U0010ffff"
        for seed in (1, -1, 9, -9):
            with self.subTest(seed=seed):
                encoded = enc_dec().mainc("1", text, seed)
                stored = encoded.encode("utf-8").decode("utf-8")
                self.assertEqual(enc_dec().mainc("2", stored, seed), text)

    def test_decrypt_can_be_repeated(self):
        decoder = enc_dec()
        self.assertEqual(decoder.mainc("2", "qmogI", 123), "Hello")
        self.assertEqual(decoder.Decrypt(), "Hello")
        self.assertEqual(decoder.private_text, "qmogI")

    def test_invalid_inputs_raise_instead_of_returning_text(self):
        for mode, text, seed, error in (
            ("?", "abc", 1, ValueError),
            ("1", None, 1, TypeError),
            ("2", None, 1, TypeError),
            ("2", "abc", None, TypeError),
            ("1", "abc", "xyz", ValueError),
            ("1", "abc", 1.5, TypeError),
            ("1", "abc", True, TypeError),
            ("1", "\ud800", 1, ValueError),
            ("2", "\udfff", 1, ValueError),
        ):
            with self.subTest(mode=mode, text=text, seed=seed):
                with self.assertRaises(error):
                    enc_dec().mainc(mode, text, seed)


if __name__ == "__main__":
    unittest.main()
