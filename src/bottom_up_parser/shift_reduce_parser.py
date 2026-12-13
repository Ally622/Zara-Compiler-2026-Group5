from pathlib import Path
import sys
# 1. GRAMMAR PRODUCTIONS
# Production 0 is the augmented start production.
# The remaining productions are numbered 1 to 8.

PRODUCTIONS = [
    ("S'", ("E",)),
    ("E", ("E", "-", "T")),
    ("E", ("T",)),
    ("T", ("T", "*", "F")),
    ("T", ("T", "/", "F")),
    ("T", ("F",)),
    ("F", ("id",)),
    ("F", ("num",)),
    ("F", ("(", "E", ")"))
]

START_SYMBOL = "E"

NON_TERMINALS = {"S'", "E", "T", "F"}

TERMINALS = {
    "id", "num", "-", "*", "/", "(", ")", "$"
}

# 2. LEXER TOKEN MAPPING

TOKEN_MAP = {
    "IDENTIFIER": "id",
    "INTEGER_LITERAL": "num",
    "FLOAT_LITERAL": "num",
    "SUBTRACTION": "-",
    "MULTIPLICATION": "*",
    "DIVISION": "/",
    "LPAREN": "(",
    "RPAREN": ")"
}


class ParserError(Exception):
    """Raised when an expression cannot be parsed."""
    pass

# 3. TOKEN CONVERSION

def convert_tokens(tokens):
    converted = []

    for token in tokens:
        token_type = token["type"]

        if token_type not in TOKEN_MAP:
            raise ParserError(
                f"Unsupported token '{token_type}' "
                f"at line {token.get('line', '?')}, "
                f"column {token.get('column', '?')}"
            )

        converted.append({
            "symbol": TOKEN_MAP[token_type],
            "value": token["value"],
            "type": token_type,
            "line": token.get("line", 1),
            "column": token.get("column", 1)
        })

    converted.append({
        "symbol": "$",
        "value": "$",
        "type": "EOF",
        "line": None,
        "column": None
    })

    return converted

# 4. FIRST SETS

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

            for symbol in rhs:
                before = len(first[lhs])

                first[lhs].update(first[symbol])

                if len(first[lhs]) != before:
                    changed = True

                break

    return first

# 5. FOLLOW SETS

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

                before = len(follow[symbol])

                if index + 1 < len(rhs):

                    next_symbol = rhs[index + 1]

                    follow[symbol].update(first[next_symbol])

                else:

                    follow[symbol].update(follow[lhs])

                if len(follow[symbol]) != before:
                    changed = True

    return follow

# 6. LR(0) CLOSURE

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

# 7. LR(0) GOTO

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

# 8. GENERATE LR(0) STATES

def generate_lr_states():

    initial_state = closure({(0, 0)})

    states = [initial_state]

    transitions = {}

    state_numbers = {
        initial_state: 0
    }

    symbols = [
        "E", "T", "F",
        "id", "num", "-", "*", "/", "(", ")"
    ]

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

            target_state = state_numbers[next_state]

            transitions[(index, symbol)] = target_state

        index += 1

    return states, transitions

# 9. GENERATE SLR ACTION AND GOTO TABLES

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
                f"SLR parsing conflict in state {state}: "
                f"{existing} versus {operation} "
                f"on symbol '{symbol}'"
            )

        action[state][symbol] = operation

    # Add SHIFT and GOTO operations.

    for (state, symbol), target in transitions.items():

        if symbol in TERMINALS:

            add_action(
                state,
                symbol,
                ("shift", target)
            )

        elif symbol in NON_TERMINALS:

            goto_table.setdefault(state, {})

            goto_table[state][symbol] = target

    # Add REDUCE and ACCEPT operations.

    for state_number, state in enumerate(states):

        for production_index, dot_position in state:

            lhs, rhs = PRODUCTIONS[production_index]

            if dot_position != len(rhs):
                continue

            # Completed augmented start production.

            if production_index == 0:

                add_action(
                    state_number,
                    "$",
                    ("accept", None)
                )

            else:

                for terminal in follow[lhs]:

                    add_action(
                        state_number,
                        terminal,
                        ("reduce", production_index)
                    )

    return action, goto_table, states, first, follow


# Generate tables automatically.

ACTION, GOTO, STATES, FIRST, FOLLOW = build_parsing_tables()

# 10. DISPLAY PARSING TABLES

def display_parsing_tables():

    print("\n========== SLR PARSING TABLE ==========")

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

    print("\n=======================================")


# 11. CREATE PARSE TREE NODES

def make_reduced_node(production_index, children):

    if production_index == 1:

        return {
            "type": "BinaryExpression",
            "operator": "-",
            "left": children[0],
            "right": children[2]
        }

    if production_index == 2:
        return children[0]

    if production_index == 3:

        return {
            "type": "BinaryExpression",
            "operator": "*",
            "left": children[0],
            "right": children[2]
        }

    if production_index == 4:

        return {
            "type": "BinaryExpression",
            "operator": "/",
            "left": children[0],
            "right": children[2]
        }

    if production_index == 5:
        return children[0]

    if production_index == 6:

        token = children[0]["token"]

        return {
            "type": "Identifier",
            "name": token["value"]
        }

    if production_index == 7:

        token = children[0]["token"]

        if token["type"] == "INTEGER_LITERAL":
            value = int(token["value"])
        else:
            value = float(token["value"])

        return {
            "type": "Literal",
            "value": value,
            "data_type": (
                "Integer"
                if token["type"] == "INTEGER_LITERAL"
                else "Float"
            )
        }

    if production_index == 8:
        return children[1]

    raise ParserError(
        f"Unknown production number: {production_index}"
    )


# 12. SHIFT-REDUCE PARSER

def parse(tokens, verbose=True):

    input_tokens = convert_tokens(tokens)

    state_stack = [0]

    symbol_stack = []

    node_stack = []

    input_position = 0

    step = 1

    if verbose:

        print("\n========== SHIFT-REDUCE PARSING ==========")

        print("Input:", " ".join(
            token["value"] for token in input_tokens
        ))

        print("------------------------------------------")

    while True:

        current_state = state_stack[-1]

        current_token = input_tokens[input_position]

        lookahead = current_token["symbol"]

        operation = ACTION.get(
            current_state, {}
        ).get(lookahead)

        # Display current parsing state.

        if verbose:

            stack_display = ["0"]

            for symbol, state in zip(
                symbol_stack,
                state_stack[1:]
            ):

                stack_display.extend(
                    [symbol, str(state)]
                )

            remaining_input = " ".join(
                token["value"]
                for token in input_tokens[input_position:]
            )

            print(f"\nStep {step}")

            print("Stack:", " ".join(stack_display))

            print("Input:", remaining_input)

        # ERROR OPERATION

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

        # SHIFT OPERATION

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
                    f"and move to state {target_state}"
                )

        # REDUCE OPERATION

        elif operation_type == "reduce":

            production_index = argument

            lhs, rhs = PRODUCTIONS[production_index]

            number_to_pop = len(rhs)

            if verbose:

                print(
                    f"ACTION: REDUCE using production "
                    f"{production_index}: "
                    f"{lhs} -> {' '.join(rhs)}"
                )

            children = []

            if number_to_pop:

                children = node_stack[-number_to_pop:]

                del node_stack[-number_to_pop:]

                del symbol_stack[-number_to_pop:]

                del state_stack[-number_to_pop:]

            new_node = make_reduced_node(
                production_index,
                children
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

                print(
                    f"GOTO: Move to state {next_state}"
                )

        # ACCEPT OPERATION

        elif operation_type == "accept":

            if verbose:

                print("\nACTION: ACCEPT")

                print(
                    "SUCCESS: Expression parsed successfully."
                )

                print("------------------------------------------")

            if not node_stack:
                raise ParserError("Empty parse tree.")

            return node_stack[-1]

        step += 1


# 13. MAIN PROGRAM / DEMONSTRATION

if __name__ == "__main__":

    # Add the src directory to Python's import path.

    project_src = Path(__file__).resolve().parents[1]

    if str(project_src) not in sys.path:

        sys.path.insert(0, str(project_src))

    from lexer.lexer import tokenize

    print("\nZARA BOTTOM-UP SHIFT-REDUCE PARSER")

    print("==========================================")

    display_parsing_tables()

    test_expressions = [
        "age - 5 * 2",
        "(age - 5) * 2",
        "age / 5 - 2"
    ]

    for expression in test_expressions:

        print("\n\nTEST EXPRESSION:", expression)

        try:

            tokens = tokenize(expression)

            tree = parse(tokens)

            print("\nPARSE TREE:")

            print(tree)

        except (ParserError, Exception) as error:

            print("\nPARSING FAILED:", error)

    print("\n\nINVALID EXPRESSION TESTS")

    invalid_expressions = [
        "age - * 5",
        "(age - 5",
        "age /"
    ]

    for expression in invalid_expressions:

        print("\nTesting:", expression)

        try:

            tokens = tokenize(expression)

            parse(tokens, verbose=False)

            print("ERROR: Invalid expression was accepted.")

        except Exception as error:

            print("PASS: Invalid expression rejected.")

            print("Reason:", error)

    print("\n========== TESTING COMPLETED ==========")
