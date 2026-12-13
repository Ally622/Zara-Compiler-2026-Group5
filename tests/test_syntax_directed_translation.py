
import sys
import unittest

sys.path.insert(0, "src")

from lexer.lexer import tokenize
from parser.parser import Parser
from syntax_directed_translation.translator import SyntaxDirectedTranslator


class TestSyntaxDirectedTranslation(unittest.TestCase):

    def translate_source(self, source):
        tokens = tokenize(source)
        ast = Parser(tokens).parse()
        translator = SyntaxDirectedTranslator()
        return translator.translate(ast)

    def test_variable_declaration(self):
        result = self.translate_source("Integer age = 20")

        self.assertEqual(result, [
            "DECLARE Integer age",
            "age = 20"
        ])

    def test_assignment(self):
        result = self.translate_source(
            "Integer age = 20\nage = 25"
        )

        self.assertEqual(result[-1], "age = 25")

    def test_arithmetic_expression(self):
        result = self.translate_source(
            "Integer result = 10 - 2 * 3"
        )

        self.assertEqual(result, [
            "DECLARE Integer result",
            "result = 10 - 2 * 3"
        ])

    def test_if_else_statement(self):
        source = """
Integer age = 20
if (age > 18) {
    age = age - 1
} else {
    age = 0
}
"""
        result = self.translate_source(source)

        self.assertIn("IF age > 18", result)
        self.assertIn("ELSE", result)
        self.assertIn("END_IF", result)

    def test_function_translation(self):
        source = """
function double(Integer value) {
    return value
}
"""
        result = self.translate_source(source)

        self.assertEqual(result, [
            "FUNCTION double(Integer value)",
            "RETURN value",
            "END_FUNCTION"
        ])


if __name__ == "__main__":
    unittest.main()
