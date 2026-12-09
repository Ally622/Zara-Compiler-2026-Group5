
from .lexer import TOKEN_REGEX, DATA_TYPES, KEYWORDS


def tokenize_with_recovery(source_code):
    """
    Recognize valid Zara tokens, report lexical errors,
    and continue scanning after an invalid character.
    """

    tokens = []
    errors = []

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

        # Report invalid characters and continue scanning
        if token_type == "MISMATCH":
            errors.append({
                "message": f"Unexpected character '{token_value}'",
                "line": line_number,
                "column": column
            })
            continue

        # Store recognized tokens
        tokens.append({
            "type": token_type,
            "value": token_value,
            "line": line_number,
            "column": column
        })

    return tokens, errors
