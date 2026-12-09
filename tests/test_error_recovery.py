
import sys
sys.path.insert(0, "src")

from lexer.error_handler import tokenize_with_recovery


# Test 1: Detect multiple invalid characters
source = 'Integer age = 20 @ Float marks = 85.5 $ String name = "Rahab" %'

tokens, errors = tokenize_with_recovery(source)

assert len(errors) == 3
assert len(tokens) == 12

print("PASS: Multiple lexical errors are detected.")
print("PASS: Valid tokens are recognized after errors.")


# Test 2: Check line and column positions
source = """Integer age = 20
Float marks = 85.5 @
String name = "Rahab" $
"""

tokens, errors = tokenize_with_recovery(source)

assert len(errors) == 2
assert errors[0]["line"] == 2
assert errors[0]["column"] == 20
assert errors[1]["line"] == 3
assert errors[1]["column"] == 23

print("PASS: Multiline error positions are correct.")

print("\nAll error recovery tests completed.")
