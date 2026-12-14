import sys
import unittest
from pathlib import Path

PROJECT_FOLDER = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_FOLDER))

from src.lexer.lexer import tokenize
from src.parser.parser import Parser
from src.semantic_analyzer.semantic_analyzer import SemanticAnalyzer
from src.intermediate_code.tac_generator import TACGenerator


class TestObjectOrientedZara(unittest.TestCase):

    def analyze(self, source):
        ast = Parser(tokenize(source)).parse()
        self.assertEqual(ast["errors"], [])
        return SemanticAnalyzer().analyze(ast), ast

    def test_class_declaration_and_attributes(self):
        result, _ = self.analyze("""
class Person {
    Integer age = 20
}
""")
        self.assertTrue(result["success"], result["errors"])

    def test_object_creation_and_attribute_access(self):
        result, _ = self.analyze("""
class Person {
    Integer age = 20
}
Person p = new Person()
Integer age = p.age
""")
        self.assertTrue(result["success"], result["errors"])

    def test_method_declaration_and_call(self):
        result, ast = self.analyze("""
class Person {
    Integer age = 20
    function setAge(Integer value) {
        this.age = value
    }
    function getAge() {
        return this.age
    }
}
Person p = new Person()
p.setAge(25)
Integer age = p.getAge()
""")
        self.assertTrue(result["success"], result["errors"])
        tac = TACGenerator().generate(ast)
        self.assertTrue(any("class Person" in item for item in tac))
        self.assertTrue(any("p.setAge" in item or "setAge" in item for item in tac))

    def test_inheritance_and_inherited_method(self):
        result, _ = self.analyze("""
class Person {
    function greet() {
        return 1
    }
}
class Employee extends Person {
}
Employee e = new Employee()
Integer value = e.greet()
""")
        self.assertTrue(result["success"], result["errors"])

    def test_method_override(self):
        result, _ = self.analyze("""
class Person {
    function greet(Integer value) {
        return value
    }
}
class Employee extends Person {
    function greet(Integer value) {
        return value
    }
}
""")
        self.assertTrue(result["success"], result["errors"])

    def test_undefined_class(self):
        result, _ = self.analyze("Person p = new Person()\n")
        self.assertFalse(result["success"])
        self.assertTrue(any("has not been declared" in e for e in result["errors"]))

    def test_invalid_attribute_access(self):
        result, _ = self.analyze("""
class Person {
    Integer age = 20
}
Person p = new Person()
Integer value = p.name
""")
        self.assertFalse(result["success"])

    def test_invalid_method_call_arguments(self):
        result, _ = self.analyze("""
class Person {
    function setAge(Integer value) {
        this.age = value
    }
}
Person p = new Person()
p.setAge()
""")
        self.assertFalse(result["success"])

    def test_undefined_base_class(self):
        result, _ = self.analyze("class Child extends Missing {}\n")
        self.assertFalse(result["success"])
        self.assertTrue(any("undefined class" in e for e in result["errors"]))

    def test_circular_inheritance(self):
        result, _ = self.analyze("""
class A extends B {}
class B extends A {}
""")
        self.assertFalse(result["success"])
        self.assertTrue(any("Circular inheritance" in e for e in result["errors"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
