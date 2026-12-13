
import sys
import unittest

sys.path.insert(0, "src")

from lexer.lexer import tokenize
from parser.parser import Parser
from intermediate_code.tac_generator import TACGenerator


class TestTACGenerator(unittest.TestCase):
    """Tests for Zara's Three-Address Code generator."""

    def generate_tac(self, source_code):
        """Convert Zara source code into TAC instructions."""
        tokens = tokenize(source_code)
        ast = Parser(tokens).parse()

        generator = TACGenerator()
        return generator.generate(ast)

    def test_arithmetic_precedence(self):
        """Multiplication should be evaluated before subtraction."""
        source_code = "Integer result = 10 - 2 * 3"

        expected = [
            "t1 = 2 * 3",
            "t2 = 10 - t1",
            "result = t2"
        ]

        self.assertEqual(self.generate_tac(source_code), expected)

    def test_assignment(self):
        """Variables should receive their assigned values correctly."""
        source_code = """
Integer result = 10
result = result - 2
"""

        expected = [
            "result = 10",
            "t1 = result - 2",
            "result = t1"
        ]

        self.assertEqual(self.generate_tac(source_code), expected)

    def test_if_else_statement(self):
        """Generate conditional jumps and labels for if-else."""
        source_code = """
Integer age = 20
if (age > 18) {
    age = age - 1
} else {
    age = age - 2
}
"""

        instructions = self.generate_tac(source_code)

        self.assertTrue(
            any(item.startswith("ifFalse ") for item in instructions)
        )
        self.assertTrue(
            any(item.startswith("goto ") for item in instructions)
        )
        self.assertTrue(
            any(item.endswith(":") for item in instructions)
        )

    def test_for_loop(self):
        """Generate labels and jumps for a for loop."""
        source_code = """
Integer i = 0
for (Integer j = 0; j > 3; j = j - 1) {
    i = i - 1
}
"""

        instructions = self.generate_tac(source_code)

        self.assertIn("j = 0", instructions)
        self.assertTrue(
            any(item.endswith(":") for item in instructions)
        )
        self.assertTrue(
            any(item.startswith("ifFalse ") for item in instructions)
        )
        self.assertTrue(
            any(item.startswith("goto ") for item in instructions)
        )

    def test_do_while_loop(self):
        """Generate TAC for a do-while loop."""
        source_code = """
Integer count = 3
do {
    count = count - 1
} while (count > 0)
"""

        instructions = self.generate_tac(source_code)

        label_index = next(
            i for i, item in enumerate(instructions)
            if item.endswith(":")
        )

        assignment_index = next(
            i for i, item in enumerate(instructions)
            if i > label_index and item.startswith("count =")
        )

        jump_index = next(
            i for i, item in enumerate(instructions)
            if i > assignment_index and item.startswith("if ")
        )

        self.assertLess(label_index, assignment_index)
        self.assertLess(assignment_index, jump_index)
        self.assertIn("if t2 goto L1", instructions)

    def test_function_translation(self):
        """Generate TAC for a function declaration and return."""
        source_code = """
function calculate(Integer value) {
    return value - 2
}
"""

        instructions = self.generate_tac(source_code)

        self.assertIn("function calculate(value)", instructions)
        self.assertIn("t1 = value - 2", instructions)
        self.assertIn("return t1", instructions)
        self.assertIn("end function", instructions)

    def test_function_call(self):
        """Function arguments should be passed before the call."""
        source_code = """
Integer result = calculate(10, 2)
"""

        instructions = self.generate_tac(source_code)

        param1_index = instructions.index("param 10")
        param2_index = instructions.index("param 2")

        call_index = next(
            i for i, item in enumerate(instructions)
            if "call calculate, 2" in item
        )

        self.assertLess(param1_index, call_index)
        self.assertLess(param2_index, call_index)

        self.assertEqual(
            instructions[call_index],
            "t1 = call calculate, 2"
        )


if __name__ == "__main__":
    unittest.main()
