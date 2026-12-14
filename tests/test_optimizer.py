import unittest

from src.intermediate_code.optimizer import IntermediateCodeOptimizer


class TestIntermediateCodeOptimizer(unittest.TestCase):

    def setUp(self):
        self.optimizer = IntermediateCodeOptimizer()

    def test_constant_folding_integer_and_propagation(self):
        original = ["t1 = 10 * 5", "t2 = t1 + 20", "x = t2"]
        result = self.optimizer.constant_folding(original)
        self.assertEqual(result, ["t1 = 50", "t2 = 70", "x = 70"])

    def test_constant_folding_floats(self):
        result = self.optimizer.constant_folding(["t1 = 2.5 * 4"])
        self.assertEqual(result, ["t1 = 10.0"])

    def test_multiple_operations(self):
        result = self.optimizer.constant_folding(
            ["t1 = 10 - 2", "t2 = t1 * 3", "t3 = t2 + 4"]
        )
        self.assertEqual(result, ["t1 = 8", "t2 = 24", "t3 = 28"])

    def test_division_by_zero_is_not_folded(self):
        result = self.optimizer.constant_folding(["t1 = 10 / 0"])
        self.assertEqual(result, ["t1 = 10 / 0"])

    def test_constant_folding_does_not_freeze_loop_updates(self):
        original = [
            "i = 10", "L1:", "t1 = i > 0",
            "ifFalse t1 goto L2", "t2 = i - 1",
            "i = t2", "goto L1", "L2:",
        ]
        result = self.optimizer.constant_folding(original)
        self.assertIn("t2 = i - 1", result)
        self.assertIn("i = t2", result)
        self.assertNotIn("t2 = 9", result)

    def test_dead_assignment_and_unused_temporary(self):
        original = ["x = 10", "y = 20", "z = x + 5", "print z"]
        result = self.optimizer.dead_code_elimination(original)
        self.assertNotIn("y = 20", result)
        self.assertIn("z = x + 5", result)

    def test_side_effect_call_is_preserved(self):
        original = ["t1 = call calculate, 1", "x = t1"]
        result = self.optimizer.dead_code_elimination(original)
        self.assertIn("t1 = call calculate, 1", result)

    def test_unreachable_code_after_goto(self):
        original = ["goto L1", "x = 10", "L1:", "print x"]
        result = self.optimizer.dead_code_elimination(original)
        self.assertNotIn("x = 10", result)

    def test_dead_code_elimination_preserves_loop_updates(self):
        original = [
            "i = 10", "L1:", "t1 = i > 0",
            "ifFalse t1 goto L2", "i = i - 1",
            "goto L1", "L2:",
        ]
        result = self.optimizer.dead_code_elimination(original)
        self.assertIn("i = i - 1", result)
        self.assertIn("goto L1", result)

    def test_loop_invariant_expression_is_moved(self):
        original = [
            "L1:", "ifFalse i > 10 goto L2",
            "t1 = a * b", "y = t1 + i",
            "goto L1", "L2:",
        ]
        result = self.optimizer.loop_invariant_code_motion(original)
        self.assertLess(result.index("t1 = a * b"), result.index("L1:"))

    def test_loop_variant_expression_is_not_moved(self):
        original = [
            "L1:", "ifFalse i > 10 goto L2",
            "t1 = i * b", "goto L1", "L2:",
        ]
        result = self.optimizer.loop_invariant_code_motion(original)
        invariant_index = result.index("L1:")
        variant_index = result.index("t1 = i * b")
        self.assertGreater(variant_index, invariant_index)

    def test_integrated_optimize(self):
        original = [
            "x = 10", "y = 20", "t1 = 10 * 5",
            "z = t1 + 20", "print z",
        ]
        result = self.optimizer.optimize(original)
        self.assertIn("z = 70", result)
        self.assertNotIn("y = 20", result)


if __name__ == "__main__":
    unittest.main(verbosity=2)
