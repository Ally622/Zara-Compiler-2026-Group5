import sys
import unittest
from pathlib import Path

project_folder = Path(__file__).resolve().parents[1]
src_folder = project_folder / "src"
sys.path.insert(0, str(src_folder))

from lexer.lexer import tokenize
from parser.parser import Parser
from semantic_analyzer import SemanticAnalyzer


class TestSemanticAnalyzer(unittest.TestCase):

    def analyze_program(self, source):
        tokens = tokenize(source)
        ast = Parser(tokens).parse()

        analyzer = SemanticAnalyzer()
        return analyzer.analyze(ast)

    def test_valid_variable_declarations(self):
        source = """
        Integer age = 20
        Float marks = 85.5
        String name = "Ivy"
        Array scores = [70, 80, 90]
        Stack history = [10, 20, 30]
        """

        result = self.analyze_program(source)
        self.assertTrue(result["success"], result["errors"])

    def test_valid_integer_assignment(self):
        source = """
        Integer age = 20
        age = 25
        """

        result = self.analyze_program(source)
        self.assertTrue(result["success"], result["errors"])

    def test_invalid_type_assignment(self):
        source = """
        Integer age = 20
        age = "twenty"
        """

        result = self.analyze_program(source)
        self.assertFalse(result["success"])
        self.assertTrue(result["errors"])

    def test_undeclared_variable(self):
        source = """
        age = 20
        """

        result = self.analyze_program(source)
        self.assertFalse(result["success"])
        self.assertIn(
            "Variable 'age' has not been declared.",
            result["errors"]
        )

    def test_duplicate_variable_declaration(self):
        source = """
        Integer age = 20
        Integer age = 25
        """

        result = self.analyze_program(source)
        self.assertFalse(result["success"])

    def test_invalid_arithmetic_operation(self):
        source = """
        String name = "Ivy"
        Integer result = name * 5
        """

        result = self.analyze_program(source)
        self.assertFalse(result["success"])

    def test_valid_if_condition(self):
        source = """
        Integer age = 20

        if (age > 18) {
            age = age - 1
        }
        """

        result = self.analyze_program(source)
        self.assertTrue(result["success"], result["errors"])

    def test_invalid_comparison_condition(self):
        source = """
        String name = "Ivy"

        if (name > 18) {
            name = "Grace"
        }
        """

        result = self.analyze_program(source)
        self.assertFalse(result["success"])

    def test_nested_scope(self):
        source = """
        if (20 > 18) {
            Integer score = 90
        }
        """

        result = self.analyze_program(source)
        self.assertTrue(result["success"], result["errors"])

        # A variable declared inside the block must not
        # remain visible in the global scope.
        self.assertNotIn("score", result["global_symbols"])

    def test_variable_outside_scope(self):
        source = """
        if (20 > 18) {
            Integer score = 90
        }

        score = 95
        """

        result = self.analyze_program(source)
        self.assertFalse(result["success"])

    def test_valid_function(self):
        source = """
        function subtract(Integer a, Integer b) {
            return a - b
        }
        """

        result = self.analyze_program(source)
        self.assertTrue(result["success"], result["errors"])

    def test_duplicate_function_parameter(self):
        source = """
        function calculate(Integer value, Integer value) {
            return value
        }
        """

        result = self.analyze_program(source)
        self.assertFalse(result["success"])

    def test_function_argument_count(self):
        source = """
        function calculate(Integer value) {
            return value
        }

        Integer result = calculate(10, 20)
        """

        result = self.analyze_program(source)
        self.assertFalse(result["success"])

    def test_function_argument_type(self):
        source = """
        function calculate(Integer value) {
            return value
        }

        Integer result = calculate("hello")
        """

        result = self.analyze_program(source)
        self.assertFalse(result["success"])

    def test_return_outside_function(self):
        source = """
        return 10
        """

        result = self.analyze_program(source)
        self.assertFalse(result["success"])

    def test_inconsistent_function_return_types(self):
        source = """
        function calculate(Integer value) {
            if (value > 0) {
                return value
            } else {
                return "invalid"
            }
        }
        """

        result = self.analyze_program(source)
        self.assertFalse(result["success"])

    def test_function_without_return(self):
        source = """
        function display(Integer value) {
            Integer result = value
        }
        """

        result = self.analyze_program(source)
        self.assertTrue(result["success"], result["errors"])

    def test_variable_declared_inside_for_loop_scope(self):
        source = """
        for (Integer i = 0; i > 0; i = i - 1) {
            Integer score = 90
        }
        """

        result = self.analyze_program(source)
        self.assertTrue(result["success"], result["errors"])
        self.assertNotIn("i", result["global_symbols"])
        self.assertNotIn("score", result["global_symbols"])

    def test_loop_variable_not_accessible_outside_loop(self):
        source = """
        for (Integer i = 0; i > 0; i = i - 1) {
            Integer score = 90
        }

        score = 95
        """

        result = self.analyze_program(source)
        self.assertFalse(result["success"])

    def test_array_with_valid_element_types(self):
        source = """
        Array values = [10, 20, 30]
        """
        result = self.analyze_program(source)
        self.assertTrue(result["success"], result["errors"])

    def test_array_with_incompatible_element_types(self):
        source = """
        Array values = [10, "twenty"]
        """
        result = self.analyze_program(source)
        self.assertFalse(result["success"])
if __name__ == "__main__":
    unittest.main(verbosity=2)
