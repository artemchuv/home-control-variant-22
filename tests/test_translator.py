"""Cover the grammar, nested values, constant operations and errors."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from translator import translate
from values import ConfigError


class TranslatorTest(unittest.TestCase):
    """Exercise every language construct in variant 22."""

    def test_literals_and_nested_collections(self):
        text = "@{ x9 = (.25, @{ nested = ('строка', (), @{}); }); }"
        expected = {"x9": [0.25, {"nested": ["строка", [], {}]}]}
        self.assertEqual(translate(text), expected)
        self.assertEqual(translate("12.50"), 12.5)
        self.assertEqual(translate("''"), "")

    def test_decimal_accepts_unicode_digits(self):
        self.assertEqual(translate("١.٥"), 1.5)

    def test_declarations_and_operators(self):
        text = """
            let base = 9.0
            let total = ^[base + 2 * 4 - 3]
            (@{ result = ^[abs(5 - total) + sqrt(base)]; }, ^[base + 1])
        """
        self.assertEqual(translate(text), [{"result": 12.0}, 10.0])
        self.assertEqual(translate("^[10 - 3 - 2]"), 5.0)
        self.assertEqual(translate("^[(1 + 2) * 4]"), 12.0)

    def test_constants_store_any_value(self):
        text = "let policy = @{ name = 'local'; } (^[policy], ^[policy])"
        self.assertEqual(translate(text), [{"name": "local"}] * 2)
        with self.assertRaisesRegex(ConfigError, "unknown constant"):
            translate("^[policy]")

    def test_lexical_and_syntax_errors(self):
        cases = (
            "@{ bad_key = .5; }", "@{ 1key = .5; }", "@{ x = 1.; }",
            "@{ x = .5 }", "@{ x = 1; }", "(1.0 2.0)",
            "'open", "^[2 / 1]", "letdown = 1.0 @{}", "1.0 2.0",
        )
        for source in cases:
            with self.subTest(source=source):
                with self.assertRaisesRegex(ConfigError, "line .*column"):
                    translate(source)

    def test_semantic_errors(self):
        cases = (
            ("^[missing + 1]", "unknown constant"),
            ("let x = .5 let x = 1.5 ^[x]", "duplicate constant"),
            ("@{ x = .5; x = 1.5; }", "duplicate dictionary key"),
            ("let x = 'a' ^[x + 1]", "numeric operands"),
            ("^[pow(2)]", "unknown function"),
            ("^[sqrt(1 - 2)]", "nonnegative operand"),
        )
        for source, message in cases:
            with self.subTest(source=source):
                with self.assertRaisesRegex(ConfigError, message):
                    translate(source)
