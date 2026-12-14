# Zara Programming Language Compiler

Zara Compiler is an educational compiler-construction project written in
Python. It contains independent implementations of lexical analysis,
recursive-descent and SLR parsing, semantic analysis, syntax-directed
translation, three-address code (TAC) generation and optimization, and
educational assembly-like code generation.

The repository is a collection of compiler components, not yet a single
command-line compiler that accepts any `.zara` file and drives every phase.
The demonstration in `demo_codegen.py` runs a hard-coded source example through
lexing, recursive-descent parsing, TAC generation, optimization, and
assembly-like code generation. Semantic analysis and the alternative parsing
and translation components are available as separate Python APIs.

## Project information

| Item | Details |
|---|---|
| Course | CCS 3207 - Compiler Construction |
| Group | 5 |
| Implementation language | Python |
| Target output | Educational register-based assembly-like instructions; not native machine code |
| Dependencies | Standard library only; no dependency manifest is present |

## Repository structure

```text
src/
  lexer/                       Tokenizer
  parser/                      Recursive-descent parser and AST
  semantic_analyzer/           Type, scope, function, class and member checks
  symbol_table/                Standalone symbol table and Zara declaration reader
  bottom_up_parser/            SLR arithmetic and control-flow parsers
  syntax_directed_translation/ AST-to-text translator
  intermediate_code/           TAC generator and TAC optimizer
  code_generator/              Educational assembly-like code generator
tests/                         Unit and integration tests
sample_programs/               Zara source examples
docs/                          Grammar, parsing and semantic-analysis notes
demo_codegen.py                Hard-coded end-to-end TAC/optimization/codegen demo
```

## Compiler components and pipeline

The intended path for a source program when the APIs are composed is:

1. **Lexing** — `src/lexer/lexer.py` turns source text into token dictionaries
   containing token type, value, line and column.
2. **Top-down parsing** — `src/parser/parser.py` builds an AST and collects
   syntax errors.
3. **Semantic analysis** — `src/semantic_analyzer/semantic_analyzer.py`
   checks declarations, types, scopes, functions, classes and members.
4. **TAC generation** — `src/intermediate_code/tac_generator.py` translates
   supported AST nodes into three-address instructions.
5. **Optimization** — `src/intermediate_code/optimizer.py` applies constant
   folding, dead-code elimination and simple loop-invariant code motion.
6. **Code generation** — `src/code_generator/machine_code_generator.py`
   translates supported TAC into educational assembly-like instructions.

`demo_codegen.py` exercises lexing, parsing, TAC generation, optimization and
code generation in that order. It prints both original and optimized TAC and
uses the optimized TAC for assembly generation. It does **not** invoke semantic
analysis. The components can also be called individually from Python.

The SLR parsers in `src/bottom_up_parser/` are alternative parsing
demonstrations, not stages used by `demo_codegen.py`. The
`SyntaxDirectedTranslator` is another AST consumer; it is not part of the demo
code-generation path.

## Implemented language subset

The recursive-descent lexer/parser currently recognize:

- Types: `Integer`, `Float`, `String`, `Array`, and `Stack`.
- Numeric and quoted string literals; identifiers and array literals.
- Assignment, `+`, `-`, `*`, `/`, `>`, and `==`.
- Variable declarations and assignments.
- `if`/`else`, `for`, and `do`/`while`.
- Functions, parameters, calls and return statements.
- Classes, attributes, methods, `extends`, `new`, and member access such as
  `object.member` and `this.member`.

In the recursive-descent expression parser, `*` and `/` bind more tightly than
`+` and `-`; `+` and `-` currently share a precedence level. The language
subset is not a complete general-purpose programming language.

## Technical implementation

### Lexer

`tokenize(source_code)` emits tokens for the data types, keywords, operators,
punctuation, comments, identifiers, and literals used by the implemented
grammars. Unknown characters raise `LexerError`. The lexer recognizes `+`;
the bottom-up parser grammars have a narrower operator set.

### Top-down parser

`Parser(tokens).parse()` returns a dictionary with `statements` and `errors`.
The parser uses recursive descent and panic-mode recovery, and creates AST
nodes for the supported declarations, control flow, functions, expressions,
classes and object/member expressions. The actual accepted grammar is
implemented in `src/parser/parser.py`; `docs/grammar.md` is a companion grammar
description and does not fully track every newer extension.

### Bottom-up parsers

`src/bottom_up_parser/shift_reduce_parser.py` constructs SLR parsing tables for
arithmetic expressions with identifiers, numbers, parentheses, `-`, `*`, and
`/`. `src/bottom_up_parser/control_flow_parser.py` implements a separate SLR
grammar for assignments, blocks, `if`/`else`, `for`, `do`/`while`, comparisons,
and arithmetic. These parsers produce their own parse-tree structures and
cover subsets distinct from the top-down AST parser; the control-flow grammar
does not parse declarations, functions or OOP.

### Semantic analyzer and scopes

`SemanticAnalyzer` maintains its own scope stack and symbol dictionaries.
It checks declaration and duplicate errors, identifier lookup, compatible
assignments, numeric expressions, arrays, conditions, function signatures,
arguments and returns. Its class registry provides inheritance lookup for
attributes and methods, detects undefined base classes and inheritance cycles,
and checks method-call argument counts and types.

The standalone `SymbolTable` in `src/symbol_table/symbol_table.py` is not the
scope store used by `SemanticAnalyzer`. Semantic checking is useful for the
implemented AST subset, but it does not provide complete language-wide type
rules or constructor validation.

### Standalone symbol table

`SymbolTable` supports adding, searching, updating and retrieving values of
the built-in types and has a simple class-metadata registry. `zara_reader.py`
reads basic built-in-type declarations with literal values from a Zara source
file. It is a small declaration reader, not a general parser.

### Syntax-directed translation

`SyntaxDirectedTranslator` emits textual declarations, assignments,
expressions, control-flow markers, function markers and returns from supported
AST nodes. It currently does not translate `ClassDeclaration`,
`MemberAssignment`, or `ObjectCreation` nodes.

### Three-address code

`TACGenerator` emits temporaries, labels and jumps for supported expressions,
assignments, conditionals, loops, functions and calls. It also emits TAC-like
class, attribute, object-creation and member-access instructions for the OOP
AST extensions. These OOP-specific instructions are not understood by the
current assembly-like backend.

### Optimization

`IntermediateCodeOptimizer.optimize(instructions)` runs:

1. Constant folding and propagation for supported literal arithmetic.
   Division by zero is left unfolded.
2. Dead-code elimination, preserving calls/control flow and loop-carried
   assignments.
3. Loop-invariant code motion for simple label/branch/back-edge TAC loops.

The optimizer operates on TAC strings and handles a restricted set of control
flow; it is not a general control-flow-graph optimizer.

### Assembly-like code generation

`MachineCodeGenerator` supports basic assignments, integer literals,
arithmetic/comparison operations, labels, jumps, parameters, calls and
returns. This is a simplified educational instruction format, not a native
machine-code backend. In particular, class/attribute/object TAC and array
operations are unsupported. Decimal operands are currently treated as names
when loaded, so floating-point assembly generation is not implemented.

## Group members and verified implementation

The assignments below come from the project allocation in the previous
README. Statuses are based on the source, tests and sample runs available in
this repository; they describe implementation coverage, not independently
verified authorship or Git history.

| Member | Assigned weeks | Features found and verification evidence | Status |
|---|---|---|---|
<<<<<<< Updated upstream
| 1 | Alisha Cherono | C026-01-2642/2024 | Week 1: Symbol Table; Week 8: Code Optimization; Week 9: Object-Oriented Programming |
| 2 | Rahab Wairimu | C026-01-0727/2024 | Week 2: Lexical Analysis |
| 3 | Jemimah Mumo | C026-01-0756/2024 | Week 3: Top-Down Parsing |
| 4 | Ivy Gathoni | C026-01-0750/2024 | Week 4: Bottom-Up Parsing; Week 5: Semantic Analysis |
| 5 | Morrison Njagi | C026-01-2422/2024 | Week 6: Syntax-Directed Translation; Week 7: Three-Address Code; Week 10: Machine Code Generation |
=======
| **Alisha Cherono** (`C026-01-2642/2024`) | Week 1: Symbol Table; Week 8: Code Optimization; Week 9: OOP | Week 1: standalone `SymbolTable`, `zara_reader.py`, `tests/test_symbol_table.py`, and `sample_zara_program.zara`. Week 8: optimizer and optimized demo; `tests/test_optimizer.py`, `tests/test_machine_code_generator.py`, and `week8_optimization.zara`. Week 9: parser, semantic and TAC extensions; `tests/test_oop.py`, `week9_oop.zara`, and `week9_oop_invalid.zara`. | Week 1 CRUD and built-in type validation are implemented and tested; class metadata methods are present but not directly covered by that test file. Week 8 is implemented for supported TAC patterns. Week 9 is implemented through parsing, semantic checks and TAC for a subset; constructors and assembly backend support are missing. |
| **Rahab Wairimu** (`C026-01-0727/2024`) | Week 2: Lexical Analysis | `src/lexer/lexer.py`; `tests/test_lexer.py`; lexing is also exercised by parser, integration and sample checks. | Implemented for the token set used by current grammars. |
| **Jemimah Mumo** (`C026-01-0756/2024`) | Week 3: Top-Down Parsing | `src/parser/parser.py`; `tests/test_parser.py`. | Implemented for the supported grammar with syntax-error collection and recovery. No unary operators or standalone `while` statement. |
| **Ivy Gathoni** (`C026-01-0750/2024`) | Week 4: Bottom-Up Parsing; Week 5: Semantic Analysis | SLR parsers in `src/bottom_up_parser/`; semantic checks in `src/semantic_analyzer/semantic_analyzer.py`; `tests/test_bottom_up_parser.py`, `tests/test_control_flow_parser.py`, `tests/test_semantic_analyzer.py`, and `tests/test_integration.py`. | Bottom-up parsers implemented for separate arithmetic/control-flow subsets. Core semantic analysis implemented and extended for OOP; constructor validation and some broader type rules remain absent. |
| **Morrison Njagi** (`C026-01-2422/2024`) | Week 6: Syntax-Directed Translation; Week 7: Three-Address Code; Week 10: Machine Code Generation | `src/syntax_directed_translation/translator.py`, `src/intermediate_code/tac_generator.py`, `src/code_generator/machine_code_generator.py`; tests `test_syntax_directed_translation.py`, `test_tac_generator.py`, and `test_machine_code_generator.py`. | Translator and TAC generator cover core AST constructs; the translator lacks OOP AST nodes. The assembly-like backend covers basic TAC but does not support class/OOP TAC, arrays or floating-point operands. It is a prototype, not a native backend. |
>>>>>>> Stashed changes

## Samples and verified behavior

| Sample | Verified result |
|---|---|
| [`sample_programs/sample_zara_program.zara`](sample_programs/sample_zara_program.zara) | Parses and passes semantic analysis; demonstrates built-in variable declarations. |
| [`sample_programs/week8_optimization.zara`](sample_programs/week8_optimization.zara) | Parses and passes semantic analysis. Optimization folds `folded = 10 * 5` to `folded = 50`, removes the unused assignment, moves `t2 = a * b` before the loop label, and preserves the loop decrement. Optimized TAC generates 51 assembly-like instructions. |
| [`sample_programs/week9_oop.zara`](sample_programs/week9_oop.zara) | Parses and passes semantic analysis. TAC includes `Person`, `Employee extends Person`, object creation, direct method calls and the inherited `employee.getAge()` call. |
| [`sample_programs/week9_oop_invalid.zara`](sample_programs/week9_oop_invalid.zara) | Parses but fails semantic analysis for inheriting from undefined `MissingBase` and accessing undefined attribute `unknown`. |

The current machine-code generator cannot compile the Week 9 class TAC to
assembly-like instructions. Week 9 verification therefore covers parsing,
semantic analysis and TAC generation—not assembly generation.

## Running and testing

Use Python 3 from the repository root. No third-party installation is
required; the project has no `requirements.txt`, `pyproject.toml`, or
`setup.py`.

Run the demo (prints source, original TAC, optimized TAC and assembly-like
output generated from optimized TAC):

```powershell
python demo_codegen.py
```

Run the unittest-discoverable suite:

```powershell
python -m unittest discover -s tests -p "test_*.py"
```

The lexer, top-down parser and symbol-table tests also contain top-level test
functions, so run those scripts directly as well:

```powershell
python tests/test_lexer.py
python tests/test_parser.py
python tests/test_symbol_table.py
```

For sample files, there is not yet a general `.zara` command-line compiler.
The APIs can be composed from Python; for example:

```python
from pathlib import Path
from src.lexer.lexer import tokenize
from src.parser.parser import Parser
from src.semantic_analyzer.semantic_analyzer import SemanticAnalyzer
from src.intermediate_code.tac_generator import TACGenerator
from src.intermediate_code.optimizer import IntermediateCodeOptimizer

source = Path("sample_programs/week8_optimization.zara").read_text(
    encoding="utf-8"
)
ast = Parser(tokenize(source)).parse()
analysis = SemanticAnalyzer().analyze(ast)
if ast["errors"] or not analysis["success"]:
    raise ValueError(ast["errors"] or analysis["errors"])
tac = TACGenerator().generate(ast)
optimized_tac = IntermediateCodeOptimizer().optimize(tac)
print("Original TAC:", *tac, sep="\n")
print("Optimized TAC:", *optimized_tac, sep="\n")
```

### Current test results

Verified from the repository root:

- `python -m unittest discover -s tests -p 'test_*.py'`: **89 tests passed**.
- `python tests/test_lexer.py`: all **5** script tests passed.
- `python tests/test_parser.py`: all **4** script tests passed.
- `python tests/test_symbol_table.py`: all **4** script tests passed.
- `python demo_codegen.py`: completed and displayed original TAC, optimized
  TAC, and optimized-TAC assembly output.
- The four sample files listed above were run through the recursive-descent
  parser and semantic analyzer; successful samples were also passed to TAC
  generation, and the Week 8 sample was optimized and sent through code
  generation.

These are local verification results for the current repository snapshot, not
a claim that every possible Zara program or every target feature is supported.

## Limitations and documentation notes

- The project has no single source-file CLI or orchestrator that automatically
  runs every compiler phase. `demo_codegen.py` uses hard-coded source and does
  not run semantic analysis.
- The top-down and bottom-up parsers implement different subsets. In
  particular, the bottom-up arithmetic grammar does not accept `+`, while the
  top-down parser does.
- The top-down expression parser currently treats `+` and `-` at the same
  precedence level. Unary operators are not implemented.
- OOP has no dedicated constructor declarations or constructor-signature
  validation. Method overriding validation currently checks parameter count,
  not full signature compatibility.
- `SyntaxDirectedTranslator` does not handle class/object AST nodes, and the
  assembly-like backend does not handle class/OOP TAC, array TAC or floating
  point operands.
- The optimizer handles straightforward string-based TAC patterns; it does
  not implement general data-flow or control-flow-graph analysis.
- Some detailed stage documents are historical: `docs/semantic_analysis.md`
  still describes OOP semantic analysis as unimplemented and reports an older
  test count; `docs/bottom_up_parsing.md` also reports an older test count.
  The source code and current test commands/results above are the status
  evidence for this README.
