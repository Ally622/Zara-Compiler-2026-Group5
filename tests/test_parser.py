import sys
from pathlib import Path

# Make the project's src directory available to the test runner.
PROJECT_FOLDER = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_FOLDER / "src"))

from lexer.lexer import tokenize
from parser.parser import Parser


def test_existing_symbol_table_sample():
    """The parser accepts Member 1's existing sample declarations."""
    sample_path = PROJECT_FOLDER / "sample_programs" / "sample_zara_program.zara"
    source = sample_path.read_text(encoding="utf-8")
    result = Parser(tokenize(source)).parse()
    assert result["errors"] == [], result["errors"]
    assert len(result["statements"]) == 5
    print("PASS: Existing Zara sample declarations parse correctly.")


def test_control_structures_and_function():
    source = '''
Integer age = 20;
if (age > 18) {
    age = 20;
} else {
    age = 18;
}
for (Integer i = 0; i > 0; i = i - 1) {
    age = age - 1;
}
do {
    age = age - 1;
} while (age > 0);
function calculate(Integer x, Integer y) {
    Integer result = x * y;
    return result;
}
'''
    result = Parser(tokenize(source)).parse()
    assert result["errors"] == [], result["errors"]
    node_types = [statement["type"] for statement in result["statements"]]
    assert "IfStatement" in node_types
    assert "ForLoop" in node_types
    assert "DoWhileLoop" in node_types
    assert "FunctionDeclaration" in node_types
    print("PASS: if-else, for, do-while and function syntax is recognized.")


def test_syntax_error_recovery():
    source = "Integer age = ;\nInteger score = 90\n"
    result = Parser(tokenize(source)).parse()
    assert len(result["errors"]) >= 1
    # The parser should recover and still recognize the valid second declaration.
    names = [
        statement["name"]
        for statement in result["statements"]
        if statement["type"] == "VariableDeclaration"
    ]
    assert "score" in names
    print("PASS: Syntax error is reported and parsing continues after it.")


def test_missing_parenthesis_is_reported():
    source = "if (age > 18 {\n    age = 20;\n}\n"
    result = Parser(tokenize(source)).parse()
    assert result["errors"], "Expected a syntax error for the missing ')'"
    print("PASS: Missing closing parenthesis is reported.")


if __name__ == "__main__":
    test_existing_symbol_table_sample()
    test_control_structures_and_function()
    test_syntax_error_recovery()
    test_missing_parenthesis_is_reported()
    print("\nAll parser tests completed.")
