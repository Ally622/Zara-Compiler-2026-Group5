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
| 2 | Rahab Wairimu | C026-01-0727/2024 | Week 2: Lexical Analysis |
| 3 | Jemimah Mumo | C026-01-0756/2024 | Week 3: Top-Down Parsing |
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

**Week 8 - Code Optimization:**
- Added constant folding for integer and floating-point arithmetic.
- Added dead-code elimination with preserving assignments for calls and control flow.
- Added loop-invariant code motion for simple TAC loops.
- Integrated all passes in `src/intermediate_code/optimizer.py`.
- The optimizer pipeline is available from `IntermediateCodeOptimizer.optimize(instructions)`.
- `demo_codegen.py` prints original and optimized TAC, then generates assembly from the optimized TAC.

**Week 9 - Object-Oriented Programming:**
- Added class declarations, attributes, methods, objects and `new` expressions.
- Added inheritance with `extends`, inherited member lookup and override validation.
- Added semantic checks for undefined classes, undefined objects/members, invalid calls, argument counts and circular inheritance.
- OOP parser, semantic and TAC integration is in `src/parser/parser.py`, `src/semantic_analyzer/semantic_analyzer.py`, and `src/intermediate_code/tac_generator.py`.

### Week 8 optimization examples

Constant folding:

```text
BEFORE
t1 = 10 * 5
t2 = t1 + 20

AFTER
t1 = 50
t2 = 70
```

Dead code elimination:

```text
BEFORE
x = 10
y = 20
z = x + 5
print z

AFTER
x = 10
z = x + 5
print z
```

Loop-invariant code motion:

```text
BEFORE
L1:
ifFalse i > 10 goto L2
t1 = a * b
y = t1 + i
goto L1
L2:

AFTER
t1 = a * b
L1:
ifFalse i > 10 goto L2
y = t1 + i
goto L1
L2:
```

### Week 9 OOP syntax

```text
class Person {
    Integer age = 20

    function setAge(Integer value) {
        this.age = value
    }

    function getAge() {
        return this.age
    }
}

class Employee extends Person {
}

Employee employee = new Employee()
employee.setAge(25)
Integer age = employee.getAge()
```

Sample Zara programs:
- `sample_programs/week8_optimization.zara`
- `sample_programs/week9_oop.zara`
- `sample_programs/week9_oop_invalid.zara`

Run the demo and test suite:

```powershell
python demo_codegen.py
python -m unittest discover -s tests -p "test_*.py"
python -m unittest tests/test_optimizer.py tests/test_oop.py
```

### Member 2: Rahab Wairimu

**Assigned Tasks:**
- Week 2: Lexical Analysis

**Contributions:** To be updated as development progresses.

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
