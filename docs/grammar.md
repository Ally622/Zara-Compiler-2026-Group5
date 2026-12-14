# Zara Grammar Rules – Top-Down Parsing (Member 3)

The grammar below describes the syntax handled by the Week 3 recursive descent parser. Terminal names correspond to token types produced by `src/lexer/lexer.py`.

```text
PROGRAM              ::= STATEMENT*

STATEMENT            ::= DECLARATION
                       | ASSIGNMENT
                       | IF_STATEMENT
                       | FOR_LOOP
                       | DO_WHILE_LOOP
                       | FUNCTION_DECLARATION
                       | RETURN_STATEMENT
                       | EXPRESSION_STATEMENT

DECLARATION          ::= DATA_TYPE IDENTIFIER (ASSIGNMENT EXPRESSION)? TERMINATOR
ASSIGNMENT           ::= IDENTIFIER ASSIGNMENT EXPRESSION TERMINATOR

IF_STATEMENT         ::= "if" LPAREN CONDITION RPAREN BLOCK ("else" BLOCK)?

FOR_LOOP             ::= "for" LPAREN FOR_INITIALIZER SEMICOLON
                         CONDITION SEMICOLON ASSIGNMENT_NO_TERMINATOR
                         RPAREN BLOCK

FOR_INITIALIZER      ::= DECLARATION_NO_TERMINATOR
                       | ASSIGNMENT_NO_TERMINATOR

DO_WHILE_LOOP        ::= "do" BLOCK "while" LPAREN CONDITION RPAREN TERMINATOR

FUNCTION_DECLARATION ::= "function" IDENTIFIER LPAREN PARAMETERS? RPAREN BLOCK
PARAMETERS           ::= PARAMETER (COMMA PARAMETER)*
PARAMETER            ::= DATA_TYPE IDENTIFIER

RETURN_STATEMENT     ::= "return" EXPRESSION? TERMINATOR
BLOCK                ::= LBRACE STATEMENT* RBRACE
CONDITION            ::= EXPRESSION (GREATER_THAN | EQUALITY) EXPRESSION

EXPRESSION           ::= TERM (SUBTRACTION TERM)*
TERM                 ::= FACTOR ((MULTIPLICATION | DIVISION) FACTOR)*
FACTOR               ::= INTEGER_LITERAL
                       | FLOAT_LITERAL
                       | STRING_LITERAL
                       | IDENTIFIER
                       | IDENTIFIER (DOT IDENTIFIER)* (LPAREN ARGUMENTS? RPAREN)?
                       | LPAREN EXPRESSION RPAREN
                       | ARRAY_LITERAL

ARRAY_LITERAL        ::= LBRACKET (EXPRESSION (COMMA EXPRESSION)*)? RBRACKET
ARGUMENTS            ::= EXPRESSION (COMMA EXPRESSION)*

TERMINATOR           ::= SEMICOLON | LINE_BOUNDARY | END_OF_PROGRAM | RBRACE
```

## Notes

- `DATA_TYPE` represents `Integer`, `Float`, `String`, `Array`, or `Stack`.
- The expression grammar uses only the specified arithmetic operators: subtraction, multiplication, and division.
- Conditions use the specified comparison operators: greater-than and equality.
- The lexer removes newline tokens but retains each token's line number. The parser therefore accepts a line change as a statement boundary, as well as a semicolon.
- The `for` loop uses semicolons to separate its initializer, condition, and update sections.
- Function parameters are written as a data type followed by an identifier.
- Class declarations use `class Name { ... }`; inheritance uses `class Child extends Parent { ... }`.
- Methods use the existing function syntax inside class bodies. Objects are declared as `ClassName objectName = new ClassName()` and members use `object.member`.
- `this` refers to the current class instance inside a method.
- This grammar covers the Member 3 top-down parsing assignment; class and inheritance implementation remains with the group member assigned to object-oriented programming.
