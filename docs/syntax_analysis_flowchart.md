# Zara Compiler – Syntax Analysis Flow

```mermaid
flowchart TD
    A[Zara Source Program] --> B[Lexical Analyzer]
    B --> C[Token Stream]
    C --> D[Recursive Descent Parser]
    D --> E{Syntax Correct?}
    E -->|Yes| F[Parsed Statements]
    F --> G[Semantic Analysis]
    E -->|No| H[Report Syntax Error]
    H --> I[Panic-Mode Error Recovery]
    I --> J[Resume at a Safe Statement Boundary]
    J --> D
```

The lexer converts source code into tokens. The recursive descent parser checks whether the tokens follow the Zara grammar. Valid parsed statements are passed to the next compiler phase. When invalid syntax is found, the parser reports the line and column and uses panic-mode recovery to skip to a safe boundary such as a semicolon or the beginning of another statement.
