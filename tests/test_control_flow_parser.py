
import sys
import unittest
from pathlib import Path

project_folder = Path(__file__).resolve().parents[1]
src_folder = project_folder / "src"
sys.path.insert(0, str(src_folder))

from lexer.lexer import tokenize
from bottom_up_parser.control_flow_parser import parse, ParserError


class TestControlFlowParser(unittest.TestCase):

    def test_if_else_statement(self):
        program = """
        if (age > 18) {
            age = age - 1;
        } else {
            age = age - 2;
        }
        """
        tree = parse(tokenize(program), verbose=False)
        self.assertEqual(tree["type"], "PROGRAM")

    def test_if_without_else(self):
        program = """
        if (age > 18) {
            age = age - 1;
        }
        """
        tree = parse(tokenize(program), verbose=False)
        self.assertEqual(tree["type"], "PROGRAM")

    def test_for_loop(self):
        program = """
        for (age = 0; age > 10; age = age - 1) {
            age = age - 1;
        }
        """
        tree = parse(tokenize(program), verbose=False)
        self.assertEqual(tree["type"], "PROGRAM")

    def test_do_while_loop(self):
        program = """
        do {
            age = age - 1;
        } while (age > 0);
        """
        tree = parse(tokenize(program), verbose=False)
        self.assertEqual(tree["type"], "PROGRAM")

    def test_nested_conditional(self):
        program = """
        if (age > 18) {
            if (age == 20) {
                age = age - 1;
            } else {
                age = age - 2;
            }
        }
        """
        tree = parse(tokenize(program), verbose=False)
        self.assertEqual(tree["type"], "PROGRAM")

    def test_equality_condition(self):
        program = """
        if (age == 20) {
            age = age - 1;
        }
        """
        tree = parse(tokenize(program), verbose=False)
        self.assertEqual(tree["type"], "PROGRAM")

    def test_missing_condition(self):
        program = """
        if (age) {
            age = age - 1;
        }
        """
        with self.assertRaises(ParserError):
            parse(tokenize(program), verbose=False)

    def test_malformed_for_loop(self):
        program = """
        for (age = 0; age > 10) {
            age = age - 1;
        }
        """
        with self.assertRaises(ParserError):
            parse(tokenize(program), verbose=False)

    def test_missing_closing_brace(self):
        program = """
        if (age > 18) {
            age = age - 1;
        """
        with self.assertRaises(ParserError):
            parse(tokenize(program), verbose=False)

    def test_malformed_do_while(self):
        program = """
        do {
            age = age - 1;
        } while (age > 0)
        """
        with self.assertRaises(ParserError):
            parse(tokenize(program), verbose=False)


if __name__ == "__main__":
    unittest.main(verbosity=2)
