# Zara Programming Language Compiler

## 1. Project Information

- **Course:** CCS 3207 - Compiler Construction
- **Group:** 5
- **Project Duration:** 11 Weeks
- **Programming Language:** Python
- **Development Environment:** Visual Studio Code
- **Version Control:** Git and GitHub

## 2. Project Description

This project involves the design and implementation of a compiler for the Zara Programming Language.

The compiler will process Zara source programs through different compilation stages, including lexical analysis, syntax analysis, semantic analysis, intermediate code generation, code optimization, and machine code generation.

## 3. Project Objectives

- To design and implement a compiler for the Zara Programming Language.
- To develop a symbol table for managing program identifiers.
- To implement lexical and syntax analysis.
- To perform semantic checking.
- To generate and optimize intermediate code.
- To support object-oriented programming features.
- To generate machine code.
- To implement error detection and handling.

## 4. Zara Programming Language Specifications

### Data Types
- Integer
- Float
- String
- Array
- Stack

### Operators
- Assignment (=)
- Multiplication (*)
- Division (/)
- Subtraction (-)
- Greater than (>)
- Equality (==)

### Control Structures
- If-else
- Do-while
- For loop

### Other Features
- Functions and methods
- Classes and objects
- Inheritance

## 5. Compiler Components

The project is divided into the following components:

1. Symbol Table
2. Lexical Analysis (Lexer)
3. Top-Down Parsing (Recursive Descent Parser)
4. Bottom-Up Parsing
5. Semantic Analysis
6. Syntax-Directed Translation
7. Three-Address Code Generation
8. Code Optimization
9. Object-Oriented Programming Support
10. Machine Code Generation
11. Error Handling and Recovery

## 6. Group Members and Responsibilities

| No. | Group Member | Registration Number | Assigned Responsibilities |
|---|---|---|---|
| 1 | Alisha Cherono | C026-01-2642/2024 | Week 1: Symbol Table; Week 8: Code Optimization; Week 9: Object-Oriented Programming |
| 2 | Rahab Wairimu | C026-01-0727/2024 | Week 2: Lexical Analysis; Week 11: Lexical Error Detection and Recovery |
| 3 | Jemimah Mumo | C026-01-0757/2024 | Week 3: Top-Down Parsing |
| 4 | Ivy Gathoni | C026-01-0750/2024 | Week 4: Bottom-Up Parsing; Week 5: Semantic Analysis |
| 5 | Morrison Njagi | C026-01-2422/2024 | Week 6: Syntax-Directed Translation; Week 7: Three-Address Code; Week 10: Machine Code Generation |

## 7. Individual Contributions and Development Progress

### Member 1: Alisha Cherono

**Assigned Tasks:**
- Week 1: Symbol Table Implementation
- Week 8: Code Optimization
- Week 9: Object-Oriented Programming Support

**Week 1 Contributions:**
- Implemented the SymbolTable class in Python.
- Added support for Integer, Float, String, Array, and Stack data types.
- Implemented adding symbols to the symbol table.
- Implemented updating existing symbols.
- Implemented searching for symbols.
- Implemented retrieving stored symbol information.
- Added validation for data types and values.
- Created a Zara sample program containing variable declarations.
- Implemented a helper program to read variable declarations from a Zara file.
- Created tests for the symbol table operations.

**Testing Results:**

The following symbol table operations have been tested successfully:
- Adding symbols
- Searching for symbols
- Updating symbols
- Retrieving symbols

**Current Status:** Week 1 implementation and initial testing completed.

### Member 2: Rahab Wairimu

**Assigned Tasks:**
- Week 2: Lexical Analysis
- Week 11: Lexical Error Detection and Recovery

**Week 2 Contributions:**
- Developed the Zara lexical analyzer using Python and regular expressions.
- Implemented recognition of Zara data types: Integer, Float, String, Array, and Stack.
- Implemented recognition of keywords, identifiers, and literals.
- Implemented recognition of all six specified Zara operators.
- Added support for comments and whitespace handling.
- Implemented token position tracking using line and column numbers.
- Created tests to verify token recognition and invalid character detection.

**Week 11 Contributions:**
- Implemented lexical error detection and recovery in a separate error handling module.
- Added meaningful error messages for unexpected characters.
- Implemented error position reporting using line and column numbers.
- Enabled the lexer to skip invalid characters and continue scanning the remaining source code.
- Created automated tests for multiple lexical errors and multiline error position tracking.

**Testing Results:**

The following tests have passed successfully:

- Recognition of data types, identifiers, and literals.
- Recognition of all Zara keywords.
- Recognition of all six Zara operators.
- Detection of invalid characters.
- Ignoring comments during tokenization.
- Detection of multiple invalid characters in one program.
- Recognition of valid tokens after encountering lexical errors.
- Correct reporting of error line and column positions across multiple lines.

**Main Files Developed:**
- `src/lexer/lexer.py`
- `src/lexer/error_handler.py`
- `tests/test_lexer.py`
- `tests/test_error_recovery.py`

**Current Status:** Week 2 lexical analysis and Week 11 lexical error detection and recovery implemented, tested, and pushed to GitHub.

### Member 3: Jemimah Mumo

**Assigned Tasks:**
- Week 3: Top-Down Parsing using Recursive Descent

**Contributions:** To be updated as development progresses.

### Member 4: Ivy Gathoni

**Assigned Tasks:**
- Week 4: Bottom-Up Parsing
- Week 5: Semantic Analysis

**Contributions:** To be updated as development progresses.

### Member 5: Morrison Njagi

**Assigned Tasks:**
- Week 6: Syntax-Directed Translation
- Week 7: Three-Address Code Generation
- Week 10: Machine Code Generation

**Contributions:** To be updated as development progresses.
