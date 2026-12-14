
import re


# Zara language data types
DATA_TYPES = {
    "Integer",
    "Float",
    "String",
    "Array",
    "Stack"
}


# Zara language keywords
KEYWORDS = {
    "if",
    "else",
    "do",
    "while",
    "for",
    "function",
    "return",
    "class",
    "extends",
    "new"
}


# Token patterns
TOKEN_SPECIFICATION = [
    ("COMMENT", r"\#[^\n]*"),
    ("FLOAT_LITERAL", r"\d+\.\d+"),
    ("INTEGER_LITERAL", r"\d+"),
    ("STRING_LITERAL", r'"([^"\\]|\\.)*"'),
    ("EQUALITY", r"=="),
    ("ASSIGNMENT", r"="),
    ("MULTIPLICATION", r"\*"),
    ("DIVISION", r"/"),
    ("SUBTRACTION", r"-"),
    ("ADDITION", r"\+"),
    ("GREATER_THAN", r">"),
    ("IDENTIFIER", r"[a-zA-Z_][a-zA-Z0-9_]*"),
    ("LBRACKET", r"\["),
    ("RBRACKET", r"\]"),
    ("LPAREN", r"\("),
    ("RPAREN", r"\)"),
    ("LBRACE", r"\{"),
    ("RBRACE", r"\}"),
    ("COMMA", r","),
    ("SEMICOLON", r";"),
    ("DOT", r"\."),
    ("NEWLINE", r"\n"),
    ("SKIP", r"[ \t\r]+"),
    ("MISMATCH", r".")
]


# Combine all patterns into one regular expression
TOKEN_REGEX = re.compile(
    "|".join(
        f"(?P<{name}>{pattern})"
        for name, pattern in TOKEN_SPECIFICATION
    )
)


class LexerError(Exception):
    """Raised when an invalid character is found."""
    pass


def tokenize(source_code):
    """
    Convert Zara source code into a list of tokens.
    Each token contains its type, value, line and column.
    """

    tokens = []

    line_number = 1
    line_start = 0

    for match in TOKEN_REGEX.finditer(source_code):

        token_type = match.lastgroup
        token_value = match.group()

        column = match.start() - line_start + 1

        # Ignore comments
        if token_type == "COMMENT":
            continue

        # Ignore spaces and tabs
        if token_type == "SKIP":
            continue

        # Track new lines
        if token_type == "NEWLINE":
            line_number += 1
            line_start = match.end()
            continue

        # Identify data types and keywords
        if token_type == "IDENTIFIER":
            if token_value in DATA_TYPES:
                token_type = "DATA_TYPE"

            elif token_value in KEYWORDS:
                token_type = "KEYWORD"

        # Report invalid characters
        if token_type == "MISMATCH":
            raise LexerError(
                f"Unexpected character '{token_value}' "
                f"at line {line_number}, column {column}"
            )

        # Store recognized token
        tokens.append({
            "type": token_type,
            "value": token_value,
            "line": line_number,
            "column": column
        })

    return tokens


def display_tokens(tokens):
    """Display all recognized tokens."""

    print("\nZARA LEXICAL ANALYSIS RESULTS")
    print("-" * 65)

    for token in tokens:
        print(
            f"Type: {token['type']:<20} "
            f"Value: {token['value']:<15} "
            f"Line: {token['line']:<5} "
            f"Column: {token['column']}"
        )

    print("-" * 65)
    print(f"Total tokens recognized: {len(tokens)}")


if __name__ == "__main__":

    sample_program = """
# Sample Zara Program

Integer age = 20
Float marks = 85.5
String name = "Alisha"
Array scores = [70, 80, 90]
Stack history = [10, 20, 30]
"""

    try:
        result = tokenize(sample_program)
        display_tokens(result)

    except LexerError as error:
        print("LEXICAL ERROR:", error)
