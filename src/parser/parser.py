class ZaraSyntaxError(Exception):
    """A syntax error found while parsing a Zara program."""

    def __init__(self, message, token=None):
        self.line = token.get("line", 1) if token else 1
        self.column = token.get("column", 1) if token else 1
        super().__init__(
            f"Syntax error at line {self.line}, column {self.column}: {message}"
        )


class Parser:
    """Recursive-descent parser using the token dictionaries from the Zara lexer."""

    STATEMENT_START_KEYWORDS = {"if", "for", "do", "function", "return", "class"}

    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0
        self.errors = []

    def at_end(self):
        return self.position >= len(self.tokens)

    @property
    def current(self):
        return None if self.at_end() else self.tokens[self.position]

    @property
    def previous(self):
        return None if self.position == 0 else self.tokens[self.position - 1]

    def check(self, token_type, value=None):
        token = self.current
        if token is None or token.get("type") != token_type:
            return False
        return value is None or token.get("value") == value

    def peek_type(self, offset=1):
        index = self.position + offset
        if index >= len(self.tokens):
            return None
        return self.tokens[index].get("type")

    def advance(self):
        if not self.at_end():
            self.position += 1
            return self.tokens[self.position - 1]
        return None

    def match(self, token_type, value=None):
        if self.check(token_type, value):
            return self.advance()
        return None

    def expect(self, token_type, description=None, value=None):
        if self.check(token_type, value):
            return self.advance()
        expected = description or token_type
        if self.current is None:
            raise ZaraSyntaxError(
                f"Expected {expected}, but reached the end of the program.",
                self.previous,
            )
        found = self.current.get("value", "token")
        raise ZaraSyntaxError(
            f"Expected {expected}, but found '{found}'.", self.current
        )

    def parse(self):
        """Parse the program and return its statements and any syntax errors."""
        statements = self._parse_statement_list(stop_at_brace=False)
        return {"statements": statements, "errors": self.errors}

    def _parse_statement_list(self, stop_at_brace):
        statements = []
        while not self.at_end() and not (stop_at_brace and self.check("RBRACE")):
            start_position = self.position
            try:
                statements.append(self.parse_statement())
            except ZaraSyntaxError as error:
                self.errors.append(str(error))
                self._synchronize(stop_at_brace)

            # Safety check: recovery must always move forward or stop.
            if self.position == start_position and not self.at_end():
                self.advance()
        return statements

    def _synchronize(self, stop_at_brace):
        """Panic-mode recovery: skip tokens to a safe statement boundary."""
        if self.check("SEMICOLON"):
            self.advance()
            return

        while not self.at_end():
            if stop_at_brace and self.check("RBRACE"):
                return
            if self.check("SEMICOLON"):
                self.advance()
                return
            if self.check("DATA_TYPE"):
                return
            if (
                self.check("KEYWORD")
                and self.current.get("value") in self.STATEMENT_START_KEYWORDS
            ):
                return
            if self.check("IDENTIFIER") and self.peek_type() == "ASSIGNMENT":
                return
            self.advance()

    def _finish_statement(self):
        """Accept ';' or a line boundary; the lexer records each token's line."""
        if self.match("SEMICOLON"):
            return
        if self.current is None or self.check("RBRACE"):
            return
        if self.previous is not None:
            previous_line = self.previous.get("line", 1)
            current_line = self.current.get("line", previous_line)
            if current_line > previous_line:
                return
        raise ZaraSyntaxError(
            "Expected ';' or a new line after the statement.", self.current
        )

    def parse_statement(self):
        if self.check("DATA_TYPE"):
            return self.parse_declaration()
        if self.check("KEYWORD", "class"):
            return self.parse_class()
        if self.check("KEYWORD", "if"):
            return self.parse_if()
        if self.check("KEYWORD", "for"):
            return self.parse_for()
        if self.check("KEYWORD", "do"):
            return self.parse_do_while()
        if self.check("KEYWORD", "function"):
            return self.parse_function()
        if self.check("KEYWORD", "return"):
            return self.parse_return()
        if self.check("IDENTIFIER"):
            # A class name followed by an object name is an object declaration.
            if self.peek_type() == "IDENTIFIER":
                return self.parse_declaration()
            if self.peek_type() == "ASSIGNMENT":
                node = self.parse_assignment()
            elif self.peek_type() == "DOT":
                node = self.parse_member_assignment_or_expression()
            else:
                node = {
                    "type": "ExpressionStatement",
                    "expression": self.parse_expression(),
                }
            self._finish_statement()
            return node
        if self.current is None:
            return None
        raise ZaraSyntaxError(
            "Unexpected token at the start of a statement.", self.current
        )

    def parse_declaration(self, in_for_header=False):
        data_type = self.current
        if not self.check("DATA_TYPE") and not self.check("IDENTIFIER"):
            raise ZaraSyntaxError("Expected a data type or class name.", self.current)
        self.advance()
        name = self.expect("IDENTIFIER", "a variable name")
        initializer = None
        if self.match("ASSIGNMENT"):
            initializer = self.parse_expression()
        if not in_for_header:
            self._finish_statement()
        return {
            "type": "VariableDeclaration",
            "data_type": data_type["value"],
            "name": name["value"],
            "initializer": initializer,
        }

    def parse_assignment(self, in_for_header=False):
        name = self.expect("IDENTIFIER", "a variable name")
        self.expect("ASSIGNMENT", "'='")
        value = self.parse_expression()
        if not in_for_header:
            self._finish_statement()
        return {"type": "Assignment", "name": name["value"], "value": value}

    def parse_member_assignment_or_expression(self, in_for_header=False):
        """Parse object.member = value and object.member(...) statements."""
        object_name = self.expect("IDENTIFIER", "an object name")
        self.expect("DOT", "'.' after an object name")
        member = self.expect("IDENTIFIER", "a member name")
        object_node = {"type": "Identifier", "name": object_name["value"]}

        if self.match("LPAREN"):
            arguments = []
            if not self.check("RPAREN"):
                while True:
                    arguments.append(self.parse_expression())
                    if not self.match("COMMA"):
                        break
            self.expect("RPAREN", "')' after the method arguments")
            return {
                "type": "ExpressionStatement",
                "expression": {
                    "type": "CallExpression",
                    "callee": {
                        "type": "MemberAccess",
                        "object": object_node,
                        "member": member["value"],
                    },
                    "arguments": arguments,
                },
            }

        if self.match("ASSIGNMENT"):
            value = self.parse_expression()
            return {
                "type": "MemberAssignment",
                "object": object_node,
                "member": member["value"],
                "value": value,
            }

        return {
            "type": "ExpressionStatement",
            "expression": {
                "type": "MemberAccess",
                "object": object_node,
                "member": member["value"],
            },
        }

    def parse_class(self):
        self.expect("KEYWORD", "'class'", value="class")
        name = self.expect("IDENTIFIER", "a class name")
        base = None
        if self.match("KEYWORD", "extends"):
            base = self.expect("IDENTIFIER", "a base class name")["value"]

        self.expect("LBRACE", "'{' to start a class body")
        attributes = []
        methods = []

        while not self.check("RBRACE") and not self.at_end():
            if self.check("KEYWORD", "function"):
                methods.append(self.parse_function())
            elif self.check("DATA_TYPE") or (
                self.check("IDENTIFIER")
                and self.peek_type() == "IDENTIFIER"
            ):
                attributes.append(self.parse_declaration())
            else:
                raise ZaraSyntaxError(
                    "Expected a class attribute or method.",
                    self.current,
                )

        self.expect("RBRACE", "'}' to close a class")
        return {
            "type": "ClassDeclaration",
            "name": name["value"],
            "base": base,
            "attributes": attributes,
            "methods": methods,
        }

    def parse_if(self):
        self.expect("KEYWORD", "'if'", value="if")
        self.expect("LPAREN", "'('")
        condition = self.parse_condition()
        self.expect("RPAREN", "')' after the if condition")
        then_body = self.parse_block()
        else_body = None
        if self.match("KEYWORD", "else"):
            else_body = self.parse_block()
        return {
            "type": "IfStatement",
            "condition": condition,
            "then_body": then_body,
            "else_body": else_body,
        }

    def parse_for(self):
        self.expect("KEYWORD", "'for'", value="for")
        self.expect("LPAREN", "'('")
        if self.check("DATA_TYPE"):
            initializer = self.parse_declaration(in_for_header=True)
        else:
            initializer = self.parse_assignment(in_for_header=True)
        self.expect("SEMICOLON", "';' after the for-loop initializer")
        condition = self.parse_condition()
        self.expect("SEMICOLON", "';' after the for-loop condition")
        update = self.parse_assignment(in_for_header=True)
        self.expect("RPAREN", "')' after the for-loop header")
        body = self.parse_block()
        return {
            "type": "ForLoop",
            "initializer": initializer,
            "condition": condition,
            "update": update,
            "body": body,
        }

    def parse_do_while(self):
        self.expect("KEYWORD", "'do'", value="do")
        body = self.parse_block()
        self.expect("KEYWORD", "'while' after the do block", value="while")
        self.expect("LPAREN", "'('")
        condition = self.parse_condition()
        self.expect("RPAREN", "')' after the do-while condition")
        self._finish_statement()
        return {"type": "DoWhileLoop", "body": body, "condition": condition}

    def parse_function(self):
        self.expect("KEYWORD", "'function'", value="function")
        name = self.expect("IDENTIFIER", "a function name")
        self.expect("LPAREN", "'('")
        parameters = []
        if not self.check("RPAREN"):
            while True:
                parameter_type = self.expect("DATA_TYPE", "a parameter data type")
                parameter_name = self.expect("IDENTIFIER", "a parameter name")
                parameters.append(
                    {
                        "data_type": parameter_type["value"],
                        "name": parameter_name["value"],
                    }
                )
                if not self.match("COMMA"):
                    break
        self.expect("RPAREN", "')' after the function parameters")
        body = self.parse_block()
        return {
            "type": "FunctionDeclaration",
            "name": name["value"],
            "parameters": parameters,
            "body": body,
        }

    def parse_return(self):
        self.expect("KEYWORD", "'return'", value="return")
        value = None
        if not self.check("SEMICOLON") and not self.check("RBRACE") and self.current:
            if self.previous is None or self.current.get("line", 1) == self.previous.get("line", 1):
                value = self.parse_expression()
        self._finish_statement()
        return {"type": "ReturnStatement", "value": value}

    def parse_block(self):
        self.expect("LBRACE", "'{' to start a block")
        statements = self._parse_statement_list(stop_at_brace=True)
        self.expect("RBRACE", "'}' to close the block")
        return statements

    def parse_condition(self):
        left = self.parse_expression()
        operator = self.match("GREATER_THAN") or self.match("EQUALITY")
        if operator is None:
            raise ZaraSyntaxError(
                "Expected '>' or '==' in the condition.", self.current or self.previous
            )
        right = self.parse_expression()
        return {
            "type": "Comparison",
            "operator": operator["value"],
            "left": left,
            "right": right,
        }

    def parse_expression(self):
        # Subtraction has lower precedence than multiplication and division.
        expression = self.parse_term()
        while self.check("SUBTRACTION") or self.check("ADDITION"):
            operator = self.advance()
            right = self.parse_term()
            expression = {
                "type": "BinaryExpression",
                "operator": operator["value"],
                "left": expression,
                "right": right,
            }
        return expression

    def parse_term(self):
        term = self.parse_factor()
        while self.check("MULTIPLICATION") or self.check("DIVISION"):
            operator = self.advance()
            right = self.parse_factor()
            term = {
                "type": "BinaryExpression",
                "operator": operator["value"],
                "left": term,
                "right": right,
            }
        return term

    def parse_factor(self):
        if self.match("KEYWORD", "new"):
            class_name = self.expect("IDENTIFIER", "a class name after 'new'")
            arguments = []
            if self.match("LPAREN"):
                if not self.check("RPAREN"):
                    while True:
                        arguments.append(self.parse_expression())
                        if not self.match("COMMA"):
                            break
                self.expect("RPAREN", "')' after object constructor arguments")
            return {
                "type": "ObjectCreation",
                "class_name": class_name["value"],
                "arguments": arguments,
            }

        if (
            self.check("INTEGER_LITERAL")
            or self.check("FLOAT_LITERAL")
            or self.check("STRING_LITERAL")
        ):
            token = self.advance()
            return {
                "type": "Literal",
                "value": token["value"],
                "literal_type": token["type"],
            }

        if self.check("IDENTIFIER"):
            node = {"type": "Identifier", "name": self.advance()["value"]}
            # Support member access and function/method calls in expressions.
            while True:
                if self.match("DOT"):
                    member = self.expect("IDENTIFIER", "a member name after '.'")
                    node = {
                        "type": "MemberAccess",
                        "object": node,
                        "member": member["value"],
                    }
                elif self.match("LPAREN"):
                    arguments = []
                    if not self.check("RPAREN"):
                        while True:
                            arguments.append(self.parse_expression())
                            if not self.match("COMMA"):
                                break
                    self.expect("RPAREN", "')' after the arguments")
                    node = {
                        "type": "CallExpression",
                        "callee": node,
                        "arguments": arguments,
                    }
                else:
                    break
            return node

        if self.match("LPAREN"):
            expression = self.parse_expression()
            self.expect("RPAREN", "')' after the expression")
            return expression

        if self.match("LBRACKET"):
            elements = []
            if not self.check("RBRACKET"):
                while True:
                    elements.append(self.parse_expression())
                    if not self.match("COMMA"):
                        break
            self.expect("RBRACKET", "']' to close the array value")
            return {"type": "ArrayLiteral", "elements": elements}

        raise ZaraSyntaxError(
            "Expected a number, string, identifier, array value or parenthesized expression.",
            self.current or self.previous,
        )


def parse_tokens(tokens):
    """Convenience function for other compiler components and tests."""
    return Parser(tokens).parse()
