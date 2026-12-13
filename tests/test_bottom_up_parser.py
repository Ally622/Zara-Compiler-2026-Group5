
import sys
import unittest
from pathlib import Path

# Locate project source directory
project_folder = Path(__file__).resolve().parents[1]
src_folder = project_folder / "src"

sys.path.insert(0, str(src_folder))

from lexer.lexer import tokenize
from bottom_up_parser.shift_reduce_parser import parse, ParserError


class TestBottomUpParser(unittest.TestCase):

    def test_simple_subtraction(self):
        tokens = tokenize("age - 5")
        tree = parse(tokens, verbose=False)

        self.assertEqual(tree["type"], "BinaryExpression")
        self.assertEqual(tree["operator"], "-")

    def test_multiplication_precedence(self):
        tokens = tokenize("age - 5 * 2")
        tree = parse(tokens, verbose=False)

        self.assertEqual(tree["operator"], "-")
        self.assertEqual(tree["right"]["operator"], "*")

    def test_parentheses(self):
        tokens = tokenize("(age - 5) * 2")
        tree = parse(tokens, verbose=False)

        self.assertEqual(tree["operator"], "*")
        self.assertEqual(tree["left"]["operator"], "-")

    def test_division(self):
        tokens = tokenize("age / 5")
        tree = parse(tokens, verbose=False)

        self.assertEqual(tree["operator"], "/")

    def test_invalid_operator_sequence(self):
        tokens = tokenize("age - * 5")

        with self.assertRaises(ParserError):
            parse(tokens, verbose=False)

    def test_missing_closing_parenthesis(self):
        tokens = tokenize("(age - 5")

        with self.assertRaises(ParserError):
            parse(tokens, verbose=False)

    def test_incomplete_expression(self):
        tokens = tokenize("age /")

        with self.assertRaises(ParserError):
            parse(tokens, verbose=False)


if __name__ == "__main__":
    unittest.main(verbosity=2)
