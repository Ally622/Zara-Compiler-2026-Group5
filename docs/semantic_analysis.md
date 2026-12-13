# Semantic Analysis in the Zara Compiler

## 1. Introduction

Semantic analysis is a compiler phase that checks whether a program is logically meaningful according to the rules of the programming language.

While syntax analysis checks whether a program follows the language grammar, semantic analysis checks whether the program uses variables, data types, functions, and expressions correctly.

The Zara compiler implements semantic analysis in:

`src/semantic_analyzer/semantic_analyzer.py`

The implementation analyzes the Abstract Syntax Tree (AST) produced by the recursive-descent parser.

## 2. Objectives of Semantic Analysis

The semantic analyzer performs the following tasks:

- Checks variable declarations.
- Detects duplicate variable declarations within the same scope.
- Detects the use of undeclared variables.
- Checks assignment data types.
- Validates arithmetic expressions.
- Checks comparison conditions.
- Validates function declarations and function calls.
- Checks function arguments and parameter types.
- Detects duplicate function parameters.
- Validates return statements.
- Manages nested scopes.

## 3. Supported Data Types

The analyzer recognizes the following Zara data types:

| Data Type | Description |
|---|---|
| Integer | Represents whole numbers. |
| Float | Represents decimal numbers. |
| String | Represents text. |
| Array | Represents a collection of elements. |
| Stack | Represents a stack collection. |

The analyzer checks whether assigned values are compatible with the declared variable type.

It also supports numeric promotion from Integer to Float.

Array literals can initialize Array and Stack variables.

## 4. Symbol and Scope Management

Semantic analysis uses symbol information to determine whether identifiers have been declared and whether they are being accessed correctly.

The semantic analyzer maintains nested scopes using a scope stack.

A scope represents an area of a program in which declared variables are accessible.

### 4.1 Variable Declaration

When a variable is declared, the analyzer checks:

1. Whether its data type is supported.
2. Whether the variable already exists in the current scope.
3. Whether its initial value is compatible with its declared type.

### 4.2 Variable Lookup

When an identifier is used, the analyzer searches the current scope and then its enclosing scopes.

If the variable cannot be found, an undeclared-variable semantic error is reported.

### 4.3 Scope Management

The analyzer creates and exits scopes for nested blocks and loops.

This ensures that variables declared inside a local scope are not automatically accessible outside that scope.

For example:

```text
for (Integer i = 0; i > 0; i = i - 1) {
    Integer score = 90
}
```

The variables `i` and `score` are local to their respective loop and block scopes.

## 5. Type Checking

Type checking ensures that operations and assignments use compatible data types.

### 5.1 Assignment Type Checking

The analyzer compares the declared variable type with the type of the assigned expression.

Example of a valid assignment:

```text
Integer age = 20
```

Example of an invalid assignment:

```text
Integer age = "twenty"
```

The second example produces a type mismatch because a String value cannot be assigned to an Integer variable.

### 5.2 Arithmetic Expression Checking

Arithmetic operations are checked to ensure that their operands are numeric.

The analyzer supports:

- Subtraction.
- Multiplication.
- Division.

It rejects operations involving incompatible non-numeric operands.

Division produces a Float result. Mixed Integer and Float arithmetic also produces a Float result.

### 5.3 Array Type Checking

The analyzer checks the types of elements inside array literals.

For example:

```text
Array values = [10, 20, 30]
```

is valid.

However:

```text
Array values = [10, "twenty"]
```

is rejected because the elements have incompatible types.

## 6. Conditional Statement Validation

The semantic analyzer checks the conditions used in control-flow statements.

The supported comparison operators are:

- Greater than (`>`).
- Equality (`==`).

The greater-than operator requires numeric operands.

The equality operator checks whether the compared values have compatible types.

These checks help prevent invalid conditions from being accepted.

## 7. Function Semantic Analysis

The analyzer supports function declarations, parameters, function calls, and return statements.

### 7.1 Function Registration

Functions are registered before the analyzer processes the main program statements.

This allows function calls to be checked against known function definitions.

The analyzer also validates parameter data types and detects duplicate parameter names.

### 7.2 Function Call Validation

When a function is called, the analyzer checks:

1. Whether the function exists.
2. Whether the number of arguments matches the number of parameters.
3. Whether each argument has a compatible data type.

### 7.3 Return Statement Validation

The analyzer checks whether return statements occur inside functions.

It also checks return types for consistency within a function.

Return statements outside function declarations produce semantic errors.

Functions without return statements are permitted.

## 8. Semantic Error Handling

The analyzer uses a `SemanticError` exception to identify semantic problems.

Errors are collected during analysis rather than immediately terminating the entire process.

Examples of semantic errors include:

- Duplicate variable declarations.
- Undeclared variables.
- Incompatible assignments.
- Invalid arithmetic operations.
- Invalid comparison conditions.
- Duplicate function parameters.
- Incorrect function argument counts.
- Incorrect function argument types.
- Return statements outside functions.
- Inconsistent function return types.

The analyzer returns a result indicating whether semantic analysis succeeded, together with any collected errors and symbol information.

## 9. Integration with Other Compiler Components

The semantic analyzer integrates with the Zara lexer and recursive-descent parser.

The process follows this sequence:

1. The lexer converts source code into tokens.
2. The parser processes the tokens and generates an Abstract Syntax Tree.
3. The semantic analyzer traverses the AST.
4. The analyzer checks declarations, scopes, expressions, functions, and types.
5. The analyzer returns a success status or a collection of semantic errors.

This integration ensures that syntactically valid programs are also checked for semantic correctness.

## 10. Testing

The semantic analyzer was tested using Python's `unittest` framework.

The test suite contains 21 tests covering:

- Valid variable declarations.
- Valid integer assignments.
- Invalid type assignments.
- Undeclared variables.
- Duplicate variable declarations.
- Arithmetic type checking.
- Conditional validation.
- Nested scopes.
- Scope accessibility.
- Valid function declarations.
- Duplicate function parameters.
- Function argument counts.
- Function argument types.
- Return statements outside functions.
- Consistent and inconsistent function return types.
- Functions without return statements.
- Valid and invalid array element types.
- Loop variable scope management.

The complete project test suite was also executed successfully:

**44 tests passed, with zero failures and zero errors.**

## 11. Limitations

The current semantic analyzer does not yet support class and object semantic validation because the existing parser does not provide complete class and object AST structures.

Function return-type inference is basic because the current function grammar does not declare explicit return types.

The analyzer also uses an Unknown type for certain expressions whose types cannot be determined from the current AST information.

These limitations can be addressed as the Zara language and its grammar are extended.

## 12. Conclusion

The semantic analyzer provides an important validation stage in the Zara compiler.

It checks variable declarations, data types, scopes, expressions, conditions, function calls, and return statements.

By detecting semantic errors before later compiler stages, it helps ensure that Zara programs are logically consistent and follow the language's defined rules.