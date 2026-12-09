
import sys
from pathlib import Path

# Allow Python to find the lexer module
project_folder = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_folder / "src"))

from lexer.lexer import tokenize, LexerError


def test_valid_tokens():
    code = """
Integer age = 20
Float marks = 85.5
String name = "Rahab"
Array scores = [70, 80, 90]
Stack history = [10, 20, 30]
"""

    tokens = tokenize(code)

    assert any(t["type"] == "DATA_TYPE" and t["value"] == "Integer" for t in tokens)
    assert any(t["type"] == "DATA_TYPE" and t["value"] == "Float" for t in tokens)
    assert any(t["type"] == "DATA_TYPE" and t["value"] == "String" for t in tokens)
    assert any(t["type"] == "DATA_TYPE" and t["value"] == "Array" for t in tokens)
    assert any(t["type"] == "DATA_TYPE" and t["value"] == "Stack" for t in tokens)

    assert any(t["type"] == "INTEGER_LITERAL" and t["value"] == "20" for t in tokens)
    assert any(t["type"] == "FLOAT_LITERAL" and t["value"] == "85.5" for t in tokens)
    assert any(t["type"] == "STRING_LITERAL" and t["value"] == '"Rahab"' for t in tokens)

    print("PASS: Data types, identifiers and literals are recognized.")


def test_keywords():
    code = "if else do while for function return class extends new"

    tokens = tokenize(code)

    keywords = [
        "if", "else", "do", "while", "for",
        "function", "return", "class", "extends", "new"
    ]

    for keyword in keywords:
        assert any(
            t["type"] == "KEYWORD" and t["value"] == keyword
            for t in tokens
        )

    print("PASS: All Zara keywords are recognized.")


def test_operators():
    code = "= * / - > =="

    tokens = tokenize(code)

    expected_operators = {
        "=": "ASSIGNMENT",
        "*": "MULTIPLICATION",
        "/": "DIVISION",
        "-": "SUBTRACTION",
        ">": "GREATER_THAN",
        "==": "EQUALITY"
    }

    for operator, expected_type in expected_operators.items():
        assert any(
            t["type"] == expected_type and t["value"] == operator
            for t in tokens
        )

    print("PASS: All six Zara operators are recognized.")


def test_invalid_character():
    code = "Integer age = 20 @"

    try:
        tokenize(code)
        print("FAIL: Invalid character was not detected.")

    except LexerError:
        print("PASS: Invalid character was detected.")


def test_comments():
    code = "# This is a comment\nInteger age = 20"

    tokens = tokenize(code)

    assert not any(t["value"] == "#" for t in tokens)

    print("PASS: Comments are ignored.")


if __name__ == "__main__":
    test_valid_tokens()
    test_keywords()
    test_operators()
    test_invalid_character()
    test_comments()

    print("\nAll lexer tests completed.")
