# Bottom-Up Parsing in the Zara Compiler

## 1. Introduction

Bottom-up parsing is a syntax analysis technique that constructs a parse tree from the input tokens by starting with the smallest elements of the input and gradually combining them into larger grammatical structures.

The Zara compiler implements bottom-up parsing using the **SLR(1) (Simple LR) parsing technique**. Two parsers are implemented:

- An arithmetic expression parser.
- A control-flow parser.

Both parsers use shift-reduce parsing and automatically generate their parsing tables from their respective grammars.

## 2. Shift-Reduce Parsing

Shift-reduce parsing is a bottom-up parsing method that uses a stack to process input tokens.

It performs four main operations:

1. **Shift:** Moves the next input token onto the stack.
2. **Reduce:** Replaces a sequence of symbols on the stack with a non-terminal according to a grammar production.
3. **Accept:** Confirms that the input has been successfully parsed.
4. **Error:** Reports invalid syntax when no valid parsing action exists.

The parser continues until the input is accepted or a syntax error is encountered.

## 3. Arithmetic Expression Parser

The arithmetic parser is implemented in:

`src/bottom_up_parser/shift_reduce_parser.py`

It recognizes arithmetic expressions involving identifiers, numeric literals, subtraction, multiplication, division, and parentheses.

### 3.1 Grammar

The grammar used is:

```text
S' → E
E  → E - T | T
T  → T * F | T / F | F
F  → id | num | ( E )
```

Where:

- `E` represents an expression.
- `T` represents a term.
- `F` represents a factor.
- `id` represents an identifier.
- `num` represents a numeric literal.

### 3.2 Operator Precedence and Associativity

The grammar establishes operator precedence through its production rules.

- Multiplication and division have higher precedence than subtraction.
- Multiplication and division have the same precedence.
- The left-recursive productions make the operators left-associative.
- Parentheses allow expressions to be grouped and evaluated according to the intended structure.

For example:

```text
a - b * c
```

is interpreted as:

```text
a - (b * c)
```

### 3.3 SLR(1) Parsing Table Construction

The arithmetic parser automatically constructs its SLR(1) parsing table through the following steps:

1. Defines the grammar productions.
2. Computes the FIRST and FOLLOW sets.
3. Constructs LR(0) item sets using closure and GOTO operations.
4. Generates the ACTION and GOTO tables.
5. Checks for parsing conflicts.

The ACTION table determines whether the parser should shift, reduce, accept, or report an error.

The GOTO table determines the next state after a reduction.

### 3.4 Parse Tree Generation

During parsing, the parser constructs a tree representing the grammatical structure of the expression.

For example:

```text
a - b * c
```

produces a structure equivalent to:

```text
        -
       / \
      a   *
         / \
        b   c
```

This representation demonstrates that multiplication is evaluated before subtraction.

## 4. Control-Flow Bottom-Up Parser

The control-flow parser is implemented in:

`src/bottom_up_parser/control_flow_parser.py`

It extends bottom-up parsing to recognize Zara statements and control-flow structures.

The supported constructs include:

- Assignment statements.
- If statements.
- If-else statements.
- For loops.
- Do-while loops.
- Nested blocks.
- Comparison expressions using `>` and `==`.
- Arithmetic expressions.

### 4.1 Grammar Structure

The grammar contains productions for statements, conditional statements, loops, blocks, conditions, and arithmetic expressions.

Braces are required around statement blocks.

The grammar uses explicit block structures to avoid ambiguity when associating `else` clauses with conditional statements.

### 4.2 Parsing Process

The control-flow parser follows the same SLR(1) construction approach as the arithmetic parser:

1. Defines the control-flow grammar.
2. Computes FIRST and FOLLOW sets.
3. Generates LR(0) item sets.
4. Constructs ACTION and GOTO tables.
5. Detects parsing conflicts.
6. Processes input tokens using shift and reduce operations.
7. Produces a parse tree when parsing succeeds.

The parser rejects malformed statements, missing braces, invalid conditions, and incomplete loop structures.

## 5. Error Handling

Both parsers detect invalid input through parsing-table lookup.

When the parser encounters a token for which no valid action exists, it raises a parsing error.

Examples of invalid input include:

- Incomplete arithmetic expressions.
- Invalid operator sequences.
- Missing closing parentheses.
- Missing closing braces.
- Missing loop conditions.
- Malformed control-flow statements.

The arithmetic parser also supports verbose parsing output, which displays the parsing process and the shift and reduce operations.

## 6. Testing

The implementation was tested using automated Python unit tests.

### Arithmetic Parser Tests

The tests cover:

- Simple subtraction.
- Division.
- Multiplication precedence.
- Parentheses.
- Invalid operator sequences.
- Incomplete expressions.
- Missing closing parentheses.

### Control-Flow Parser Tests

The tests cover:

- If statements.
- If-else statements.
- Nested conditionals.
- For loops.
- Do-while loops.
- Equality conditions.
- Missing conditions.
- Malformed loops.
- Missing closing braces.

### Integration Tests

Integration tests verify that the bottom-up parsers work alongside the Zara lexer and other compiler components.

The complete project test suite executed successfully:

**44 tests passed, with zero failures and zero errors.**

## 7. Limitations

The current control-flow grammar does not directly support variable declaration statements. It recognizes the supported assignment and control-flow constructs.

The grammar also does not currently implement class declarations, inheritance, or object creation.

These features require additional grammar productions and integration with the other compiler components.

## 8. Conclusion

The Zara compiler implements SLR(1) bottom-up parsing for arithmetic expressions and control-flow statements.

The implementation automatically constructs parsing tables, performs shift-reduce operations, generates parse trees, and detects syntax errors.

The two parsers provide an important foundation for the syntax analysis stage of the Zara compiler.