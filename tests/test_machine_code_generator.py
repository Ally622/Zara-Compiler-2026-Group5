
import unittest

from src.code_generator.machine_code_generator import MachineCodeGenerator
from src.intermediate_code.optimizer import IntermediateCodeOptimizer


class TestMachineCodeGenerator(unittest.TestCase):

    def setUp(self):
        self.generator = MachineCodeGenerator()

    def test_assignment(self):
        tac = ["result = 10"]

        output = self.generator.generate(tac)

        self.assertIn("LOADI R1, 10", output)
        self.assertIn("MOV result, R1", output)

    def test_arithmetic_multiplication(self):
        tac = ["t1 = 2 * 3"]

        output = self.generator.generate(tac)

        self.assertIn("LOADI R1, 2", output)
        self.assertIn("LOADI R2, 3", output)
        self.assertIn("MUL R3, R1, R2", output)
        self.assertIn("STORE t1, R3", output)

    def test_arithmetic_subtraction(self):
        tac = ["t1 = 10 - 4"]

        output = self.generator.generate(tac)

        self.assertIn("SUB R3, R1, R2", output)

    def test_optimized_tac_generates_optimized_assembly(self):
        original_tac = [
            "t1 = 2 * 3",
            "t2 = 10 - t1",
            "result = t2",
            "param result",
            "t3 = call print, 1",
        ]
        optimized_tac = IntermediateCodeOptimizer().optimize(original_tac)

        self.assertIn("t1 = 2 * 3", original_tac)
        self.assertIn("result = 4", optimized_tac)
        assembly = self.generator.generate(optimized_tac)

        self.assertFalse(any(item.startswith("MUL ") for item in assembly))
        self.assertFalse(any(item.startswith("SUB ") for item in assembly))
        self.assertTrue(any("LOADI" in item and ", 4" in item for item in assembly))

    def test_variable_assignment(self):
        tac = ["result = age"]

        output = self.generator.generate(tac)

        self.assertIn("LOAD R1, age", output)
        self.assertIn("MOV result, R1", output)

    def test_unconditional_jump(self):
        tac = ["goto L1"]

        output = self.generator.generate(tac)

        self.assertIn("JMP L1", output)

    def test_label(self):
        tac = ["L1:"]

        output = self.generator.generate(tac)

        self.assertIn("L1:", output)

    def test_conditional_jump(self):
        tac = ["ifFalse t1 goto L1"]

        output = self.generator.generate(tac)

        self.assertIn("LOAD R1, t1", output)
        self.assertIn("JZ R1, L1", output)

    def test_function_return(self):
        tac = ["return 10"]

        output = self.generator.generate(tac)

        self.assertIn("LOADI R1, 10", output)
        self.assertIn("RET R1", output)

    def test_function_call(self):
        tac = ["t1 = call calculate, 2"]

        output = self.generator.generate(tac)

        self.assertIn("CALL R1, calculate, 2", output)
        self.assertIn("STORE t1, R1", output)

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            self.generator.generate("not a list")


if __name__ == "__main__":
    unittest.main()
