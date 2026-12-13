
"""
ZARA CONTROL-FLOW BOTTOM-UP PARSER
SLR(1) parser for:
- if-else statements
- for loops
- do-while loops
- nested blocks
- assignment statements
- arithmetic and comparison expressions

Uses the Zara lexer.
"""

from pathlib import Path
import sys


# ============================================================
# 1. GRAMMAR PRODUCTIONS
# ============================================================

PRODUCTIONS = [
    ("S'", ("PROGRAM",)),                         # 0
    ("PROGRAM", ("STMT_LIST",)),                  # 1
    ("STMT_LIST", ("STMT_LIST", "STMT")),         # 2
    ("STMT_LIST", ()),                            # 3 epsilon
    ("STMT", ("SIMPLE",)),                        # 4
    ("STMT", ("IF_STMT",)),                       # 5
    ("STMT", ("FOR_STMT",)),                      # 6
    ("STMT", ("DO_WHILE_STMT",)),                 # 7
    ("STMT", ("BLOCK",)),                         # 8
    ("SIMPLE", ("id", "=", "EXPR", ";")),         # 9
    ("IF_STMT", ("if", "(", "COND", ")", "BLOCK", "else", "BLOCK")),  # 10
    ("IF_STMT", ("if", "(", "COND", ")", "BLOCK")),                  # 11
    ("FOR_STMT", ("for", "(", "ASSIGN", ";", "COND", ";", "ASSIGN", ")", "BLOCK")),  # 12
    ("ASSIGN", ("id", "=", "EXPR")),              # 13
    ("DO_WHILE_STMT", ("do", "BLOCK", "while", "(", "COND", ")", ";")),  # 14
    ("COND", ("EXPR", ">", "EXPR")),              # 15
    ("COND", ("EXPR", "==", "EXPR")),             # 16
    ("EXPR", ("EXPR", "-", "TERM")),              # 17
    ("EXPR", ("TERM",)),                          # 18
    ("TERM", ("TERM", "*", "FACTOR")),            # 19
    ("TERM", ("TERM", "/", "FACTOR")),            # 20
    ("TERM", ("FACTOR",)),                        # 21
    ("FACTOR", ("id",)),                          # 22
    ("FACTOR", ("num",)),                         # 23
    ("FACTOR", ("(", "EXPR", ")")),               # 24
    ("BLOCK", ("{", "STMT_LIST", "}")),            # 25
]


START_SYMBOL = "PROGRAM"

NON_TERMINALS = {
    lhs for lhs, _ in PRODUCTIONS
}

TERMINALS = {
    "id", "num", "=", "-", "*", "/", ">", "==",
    "(", ")", "{", "}", ";",
    "if", "else", "for", "do", "while", "$"
}


# ============================================================
# 2. TOKEN MAPPING
# ============================================================

TOKEN_MAP = {
    "IDENTIFIER": "id",
    "INTEGER_LITERAL": "num",
    "FLOAT_LITERAL": "num",
    "ASSIGNMENT": "=",
    "SUBTRACTION": "-",
    "MULTIPLICATION": "*",
    "DIVISION": "/",
    "GREATER_THAN": ">",
    "EQUALITY": "==",
    "LPAREN": "(",
    "RPAREN": ")",
    "LBRACE": "{",
    "RBRACE": "}",
    "SEMICOLON": ";",
}


class ParserError(Exception):
    """Raised when a Zara control-flow statement is invalid."""
    pass


def convert_tokens(tokens):
    converted = []

    for token in tokens:
        token_type = token["type"]

        if token_type == "KEYWORD":
            symbol = token["value"]

            if symbol not in {"if", "else", "for", "do", "while"}:
                raise ParserError(
                    f"Unsupported keyword '{symbol}' "
                    f"at line {token.get('line', '?')}"
                )

        elif token_type in TOKEN_MAP:
            symbol = TOKEN_MAP[token_type]

        else:
            raise ParserError(
                f"Unsupported token '{token_type}' "
                f"at line {token.get('line', '?')}, "
                f"column {token.get('column', '?')}"
            )

        converted.append({
            "symbol": symbol,
            "value": token["value"],
            "type": token_type,
            "line": token.get("line", 1),
            "column": token.get("column", 1)
        })

    last = tokens[-1] if tokens else {}

    converted.append({
        "symbol": "$",
        "value": "$",
        "type": "EOF",
        "line": last.get("line", 1),
        "column": last.get("column", 1)
    })

    return converted


# ============================================================
# 3. FIRST SETS
# ============================================================

EPSILON = "ε"


def calculate_first_sets():
    first = {
        symbol: set()
        for symbol in NON_TERMINALS
    }

    for terminal in TERMINALS:
        first[terminal] = {terminal}

    changed = True

    while changed:
        changed = False

        for lhs, rhs in PRODUCTIONS[1:]:

            if not rhs:
                if EPSILON not in first[lhs]:
                    first[lhs].add(EPSILON)
                    changed = True
                continue

            nullable = True

            for symbol in rhs:
                before = len(first[lhs])

                first[lhs].update(first[symbol] - {EPSILON})

                if len(first[lhs]) != before:
                    changed = True

                if EPSILON not in first[symbol]:
                    nullable = False
                    break

            if nullable and EPSILON not in first[lhs]:
                first[lhs].add(EPSILON)
                changed = True

    return first


def first_of_sequence(sequence, first):
    result = set()

    if not sequence:
        return {EPSILON}

    nullable = True

    for symbol in sequence:
        result.update(first[symbol] - {EPSILON})

        if EPSILON not in first[symbol]:
            nullable = False
            break

    if nullable:
        result.add(EPSILON)

    return result


# ============================================================
# 4. FOLLOW SETS
# ============================================================

def calculate_follow_sets(first):
    follow = {
        symbol: set()
        for symbol in NON_TERMINALS
    }

    follow[START_SYMBOL].add("$")

    changed = True

    while changed:
        changed = False

        for lhs, rhs in PRODUCTIONS[1:]:

            for index, symbol in enumerate(rhs):

                if symbol not in NON_TERMINALS:
                    continue

                remaining = rhs[index + 1:]

                sequence_first = first_of_sequence(
                    remaining, first
                )

                before = len(follow[symbol])

                follow[symbol].update(
                    sequence_first - {EPSILON}
                )

                if EPSILON in sequence_first:
                    follow[symbol].update(follow[lhs])

                if len(follow[symbol]) != before:
                    changed = True

    return follow


# ============================================================
# 5. LR(0) CLOSURE
# ============================================================

def closure(items):
    result = set(items)

    changed = True

    while changed:
        changed = False

        for production_index, dot_position in list(result):

            lhs, rhs = PRODUCTIONS[production_index]

            if dot_position >= len(rhs):
                continue

            next_symbol = rhs[dot_position]

            if next_symbol in NON_TERMINALS:

                for index, (new_lhs, new_rhs) in enumerate(PRODUCTIONS):

                    if new_lhs == next_symbol:
                        item = (index, 0)

                        if item not in result:
                            result.add(item)
                            changed = True

    return frozenset(result)


# ============================================================
# 6. LR(0) GOTO
# ============================================================

def goto(items, symbol):
    moved_items = set()

    for production_index, dot_position in items:

        lhs, rhs = PRODUCTIONS[production_index]

        if (
            dot_position < len(rhs)
            and rhs[dot_position] == symbol
        ):
            moved_items.add(
                (production_index, dot_position + 1)
            )

    if not moved_items:
        return frozenset()

    return closure(moved_items)


# ============================================================
# 7. GENERATE LR(0) STATES
# ============================================================

def generate_lr_states():
    initial_state = closure({(0, 0)})

    states = [initial_state]
    transitions = {}
    state_numbers = {initial_state: 0}

    symbols = sorted(TERMINALS | NON_TERMINALS - {"$"})

    index = 0

    while index < len(states):
        current_state = states[index]

        for symbol in symbols:
            next_state = goto(current_state, symbol)

            if not next_state:
                continue

            if next_state not in state_numbers:
                state_numbers[next_state] = len(states)
                states.append(next_state)

            transitions[(index, symbol)] = state_numbers[next_state]

        index += 1

    return states, transitions


# ============================================================
# 8. BUILD SLR ACTION AND GOTO TABLES
# ============================================================

def build_parsing_tables():
    first = calculate_first_sets()
    follow = calculate_follow_sets(first)

    states, transitions = generate_lr_states()

    action = {}
    goto_table = {}

    def add_action(state, symbol, operation):
        action.setdefault(state, {})

        existing = action[state].get(symbol)

        if existing is not None and existing != operation:
            raise ParserError(
                f"SLR conflict in state {state}: "
                f"{existing} versus {operation} "
                f"on symbol '{symbol}'"
            )

        action[state][symbol] = operation

    for (state, symbol), target in transitions.items():

        if symbol in TERMINALS:
            add_action(state, symbol, ("shift", target))

        elif symbol in NON_TERMINALS:
            goto_table.setdefault(state, {})
            goto_table[state][symbol] = target

    for state_number, state in enumerate(states):

        for production_index, dot_position in state:
            lhs, rhs = PRODUCTIONS[production_index]

            if dot_position != len(rhs):
                continue

            if production_index == 0:
                add_action(
                    state_number, "$", ("accept", None)
                )

            else:
                for terminal in follow[lhs]:
                    add_action(
                        state_number,
                        terminal,
                        ("reduce", production_index)
                    )

    return action, goto_table, states, first, follow


ACTION, GOTO, STATES, FIRST, FOLLOW = build_parsing_tables()


# ============================================================
# 9. PARSE TREE NODES
# ============================================================

def make_reduced_node(production_index, children):
    lhs, rhs = PRODUCTIONS[production_index]

    return {
        "type": lhs,
        "production": production_index,
        "children": children
    }


# ============================================================
# 10. DISPLAY PARSING TABLES
# ============================================================

def display_parsing_tables():
    print("\n========== CONTROL-FLOW SLR TABLE ==========")

    print("\nACTION TABLE")

    for state in sorted(ACTION):
        print(f"State {state}:")

        for symbol, operation in sorted(ACTION[state].items()):
            if operation[0] == "shift":
                description = f"S{operation[1]}"
            elif operation[0] == "reduce":
                description = f"R{operation[1]}"
            else:
                description = "ACCEPT"

            print(f"    {symbol}: {description}")

    print("\nGOTO TABLE")

    for state in sorted(GOTO):
        print(f"State {state}: {GOTO[state]}")

    print("\n============================================")


# ============================================================
# 11. SHIFT-REDUCE PARSER
# ============================================================

def parse(tokens, verbose=True):
    input_tokens = convert_tokens(tokens)

    state_stack = [0]
    symbol_stack = []
    node_stack = []

    input_position = 0
    step = 1

    if verbose:
        print("\n========== CONTROL-FLOW PARSING ==========")
        print("Input:", " ".join(
            token["value"] for token in input_tokens
        ))

    while True:
        current_state = state_stack[-1]
        current_token = input_tokens[input_position]
        lookahead = current_token["symbol"]

        operation = ACTION.get(
            current_state, {}
        ).get(lookahead)

        if verbose:
            stack_display = ["0"]

            for symbol, state in zip(
                symbol_stack, state_stack[1:]
            ):
                stack_display.extend([symbol, str(state)])

            remaining = " ".join(
                token["value"]
                for token in input_tokens[input_position:]
            )

            print(f"\nStep {step}")
            print("Stack:", " ".join(stack_display))
            print("Input:", remaining)

        if operation is None:
            expected = sorted(
                ACTION.get(current_state, {}).keys()
            )

            message = (
                f"Syntax error at line {current_token['line']}, "
                f"column {current_token['column']}: "
                f"unexpected '{current_token['value']}'. "
                f"Expected one of: {expected}"
            )

            if verbose:
                print("ACTION: ERROR")
                print(message)

            raise ParserError(message)

        operation_type, argument = operation

        # SHIFT
        if operation_type == "shift":
            target_state = argument

            symbol_stack.append(lookahead)

            node_stack.append({
                "type": "Token",
                "token": current_token
            })

            state_stack.append(target_state)
            input_position += 1

            if verbose:
                print(
                    f"ACTION: SHIFT '{current_token['value']}' "
                    f"to state {target_state}"
                )

        # REDUCE
        elif operation_type == "reduce":
            production_index = argument
            lhs, rhs = PRODUCTIONS[production_index]

            number_to_pop = len(rhs)

            if verbose:
                print(
                    f"ACTION: REDUCE using production "
                    f"{production_index}: "
                    f"{lhs} -> {' '.join(rhs) if rhs else 'ε'}"
                )

            if number_to_pop:
                children = node_stack[-number_to_pop:]

                del node_stack[-number_to_pop:]
                del symbol_stack[-number_to_pop:]
                del state_stack[-number_to_pop:]

            else:
                children = []

            new_node = make_reduced_node(
                production_index, children
            )

            symbol_stack.append(lhs)
            node_stack.append(new_node)

            next_state = GOTO.get(
                state_stack[-1], {}
            ).get(lhs)

            if next_state is None:
                raise ParserError(
                    f"Missing GOTO entry for state "
                    f"{state_stack[-1]} and symbol {lhs}"
                )

            state_stack.append(next_state)

            if verbose:
                print(f"GOTO: Move to state {next_state}")

        # ACCEPT
        elif operation_type == "accept":
            if verbose:
                print("\nACTION: ACCEPT")
                print("SUCCESS: Zara program parsed successfully.")

            if not node_stack:
                raise ParserError("Empty parse tree.")

            return node_stack[-1]

        step += 1


# ============================================================
# 12. MAIN DEMONSTRATION
# ============================================================

if __name__ == "__main__":
    project_src = Path(__file__).resolve().parents[1]

    if str(project_src) not in sys.path:
        sys.path.insert(0, str(project_src))

    from lexer.lexer import tokenize

    print("\nZARA CONTROL-FLOW BOTTOM-UP PARSER")
    print("===================================")

    display_parsing_tables()

    valid_programs = {
        "IF-ELSE": """
            if (age > 18) {
                age = age - 1;
            } else {
                age = age - 2;
            }
        """,

        "FOR LOOP": """
            for (age = 0; age > 10; age = age - 1) {
                age = age - 1;
            }
        """,

        "DO-WHILE LOOP": """
            do {
                age = age - 1;
            } while (age > 0);
        """,

        "NESTED CONDITIONAL": """
            if (age > 18) {
                if (age == 20) {
                    age = age - 1;
                } else {
                    age = age - 2;
                }
            }
        """
    }

    for name, program in valid_programs.items():
        print(f"\n\nTEST: {name}")
        print(program)

        try:
            tree = parse(tokenize(program), verbose=True)
            print("\nPASS: Program accepted.")
            print("Parse tree root:", tree["type"])

        except Exception as error:
            print("\nFAIL:", error)

    invalid_programs = {
        "MISSING CONDITION": """
            if (age) {
                age = age - 1;
            }
        """,

        "MISSING CLOSING BRACE": """
            if (age > 18) {
                age = age - 1;
        """,

        "MALFORMED FOR LOOP": """
            for (age = 0; age > 10) {
                age = age - 1;
            }
        """,

        "MALFORMED DO-WHILE": """
            do {
                age = age - 1;
            } while (age > 0)
        """
    }

    print("\n\n========== INVALID PROGRAM TESTS ==========")

    for name, program in invalid_programs.items():
        print(f"\nTEST: {name}")

        try:
            parse(tokenize(program), verbose=False)
            print("FAIL: Invalid program was accepted.")

        except ParserError as error:
            print("PASS: Invalid program rejected.")
            print("Reason:", error)

    print("\n========== DEMONSTRATION COMPLETED ==========")
