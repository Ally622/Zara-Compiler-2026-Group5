
import sys
import unittest
from pathlib import Path

PROJECT_FOLDER = Path(__file__).resolve().parents[1]
SRC_FOLDER = PROJECT_FOLDER / "src"

sys.path.insert(0, str(SRC_FOLDER))

from lexer.lexer import tokenize
from parser.parser import Parser
from semantic_analyzer import SemanticAnalyzer
from bottom_up_parser import (
    parse_arithmetic,
    parse_control_flow
)


class TestZaraIntegration(unittest.TestCase):

    def test_lexer_parser_semantic_analysis(self):
        source = """
        Integer age = 20
        Float marks = 85.5
        age = age - 2
        """

        tokens = tokenize(source)
        ast = Parser(tokens).parse()

        result = SemanticAnalyzer().analyze(ast)

        self.assertEqual(ast["errors"], [])
        self.assertTrue(result["success"], result["errors"])

    def test_invalid_semantic_program(self):
        source = """
        Integer age = 20
        age = "twenty"
        """

        tokens = tokenize(source)
        ast = Parser(tokens).parse()

        result = SemanticAnalyzer().analyze(ast)

        self.assertFalse(result["success"])

    def test_arithmetic_bottom_up_integration(self):
        source = "age - 5 * 2"

        tokens = tokenize(source)
        tree = parse_arithmetic(tokens, verbose=False)

        self.assertIsNotNone(tree)
        self.assertEqual(tree["type"], "BinaryExpression")

    def test_control_flow_bottom_up_integration(self):
        source = """
        age = 20;
        if (age > 18) {
            age = age - 1;
        } else {
            age = age - 2;
        }
        """

        tokens = tokenize(source)
        tree = parse_control_flow(tokens, verbose=False)

        self.assertIsNotNone(tree)
        self.assertEqual(tree["type"], "PROGRAM")

    def test_invalid_arithmetic_rejected(self):
        source = "age - * 5"

        tokens = tokenize(source)

        with self.assertRaises(Exception):
            parse_arithmetic(tokens, verbose=False)

    def test_invalid_control_flow_rejected(self):
        source = """
        if (age > 18) {
            age = age - 1;
        """

        tokens = tokenize(source)

        with self.assertRaises(Exception):
            parse_control_flow(tokens, verbose=False)


if __name__ == "__main__":
    unittest.main(verbosity=2)
