class SemanticError(Exception):
    """Raised when a Zara program contains a semantic error."""


class SemanticAnalyzer:
    """
    Performs semantic analysis on the AST produced by the Zara parser.

    Features:
    - Variable declaration and duplicate checking
    - Type checking and assignment validation
    - Nested scope management
    - Function declaration and function-call validation
    - Parameter validation
    - Return statement validation
    - Array and Stack element consistency
    - Condition type checking
    """

    DATA_TYPES = {"Integer", "Float", "String", "Array", "Stack"}

    def __init__(self):
        # Each dictionary represents one scope.
        self.scopes = [{}]

        # Function signatures are stored separately.
        self.functions = {}
        self.classes = {}
        self.current_class = None

        self.errors = []
        self.current_function = None

    # --------------------------------------------------
    # SCOPE MANAGEMENT
    # --------------------------------------------------

    def enter_scope(self):
        """Create a new nested scope."""
        self.scopes.append({})

    def exit_scope(self):
        """Remove the current scope."""
        if len(self.scopes) > 1:
            self.scopes.pop()

    def declare_variable(self, name, data_type):
        """Declare a variable in the current scope."""

        if data_type not in self.DATA_TYPES and data_type not in self.classes:
            if data_type not in self.DATA_TYPES:
                raise SemanticError(
                    f"Class '{data_type}' has not been declared for object '{name}'."
                )
            raise SemanticError(
                f"Unsupported data type '{data_type}' for variable '{name}'."
            )

        current_scope = self.scopes[-1]

        if name in current_scope:
            raise SemanticError(
                f"Variable '{name}' has already been declared in this scope."
            )

        current_scope[name] = {
            "type": data_type,
            "value": None
        }

    def lookup_variable(self, name):
        """Search for a variable from the innermost scope outward."""

        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]

        raise SemanticError(
            f"Variable '{name}' has not been declared."
        )

    # --------------------------------------------------
    # TYPE COMPATIBILITY
    # --------------------------------------------------

    def types_compatible(self, expected, actual):
        """Determine whether one type can be assigned to another."""

        if expected == actual:
            return True

        # An Integer can safely be assigned to a Float.
        if expected == "Float" and actual == "Integer":
            return True

        # Unknown is used for expressions whose return type
        # cannot yet be determined.
        if expected == "Unknown" or actual == "Unknown":
            return True

        return False

    def check_assignment_type(self, expected, actual, name):
        # Array literals can initialize either Array or Stack variables.
        if expected == "Stack" and actual == "Array":
            return

        if not self.types_compatible(expected, actual):
            raise SemanticError(
                f"Type mismatch for '{name}': "
                f"expected {expected}, but received {actual}."
            )

    # --------------------------------------------------
    # EXPRESSION TYPE ANALYSIS
    # --------------------------------------------------

    def analyze_expression(self, node):

        if node is None:
            return "Void"

        node_type = node.get("type")

        # Numeric and string literals
        if node_type == "Literal":
            literal_type = node.get("literal_type")

            mapping = {
                "INTEGER_LITERAL": "Integer",
                "FLOAT_LITERAL": "Float",
                "STRING_LITERAL": "String"
            }

            if literal_type not in mapping:
                raise SemanticError(
                    f"Unsupported literal type '{literal_type}'."
                )

            return mapping[literal_type]

        # Variable reference
        if node_type == "Identifier":
            if node["name"] in {"self", "this"} and self.current_class is not None:
                return self.current_class
            if self.current_class is not None:
                try:
                    attribute = self.lookup_class_member(
                        self.current_class, "attribute", node["name"]
                    )
                    return attribute["type"]
                except SemanticError:
                    pass
            variable = self.lookup_variable(node["name"])
            return variable["type"]

        # Arithmetic expressions
        if node_type == "BinaryExpression":

            operator = node["operator"]

            left_type = self.analyze_expression(node["left"])
            right_type = self.analyze_expression(node["right"])

            if left_type not in {"Integer", "Float"}:
                raise SemanticError(
                    f"Left operand of '{operator}' must be numeric, "
                    f"not {left_type}."
                )

            if right_type not in {"Integer", "Float"}:
                raise SemanticError(
                    f"Right operand of '{operator}' must be numeric, "
                    f"not {right_type}."
                )

            # Division produces a Float.
            if operator == "/":
                return "Float"

            if left_type == "Float" or right_type == "Float":
                return "Float"

            return "Integer"

        # Array literals
        if node_type == "ArrayLiteral":

            element_types = [
                self.analyze_expression(element)
                for element in node["elements"]
            ]

            if element_types:
                first_type = element_types[0]

                for element_type in element_types[1:]:
                    if not self.types_compatible(first_type, element_type):
                        raise SemanticError(
                            "Array elements must have compatible data types. "
                            f"Found {first_type} and {element_type}."
                        )

            return "Array"

        # Function calls
        if node_type == "CallExpression":

            callee = node["callee"]
            if callee.get("type") == "MemberAccess":
                object_type = self.analyze_expression(callee["object"])
                if object_type not in self.classes:
                    raise SemanticError(
                        f"Cannot call method '{callee['member']}': "
                        f"'{object_type}' is not a declared class."
                    )

                method_name = callee["member"]
                method = self.lookup_class_member(object_type, "method", method_name)
                arguments = node["arguments"]
                parameters = method["parameters"]

                if len(arguments) != len(parameters):
                    raise SemanticError(
                        f"Method '{object_type}.{method_name}' expects "
                        f"{len(parameters)} argument(s), "
                        f"but received {len(arguments)}."
                    )

                for parameter, argument in zip(parameters, arguments):
                    argument_type = self.analyze_expression(argument)
                    self.check_assignment_type(
                        parameter["data_type"], argument_type, parameter["name"]
                    )

                return method["return_type"] or "Unknown"

            if callee.get("type") != "Identifier":
                raise SemanticError("Unsupported call expression.")

            function_name = callee["name"]

            if function_name not in self.functions:
                raise SemanticError(
                    f"Function '{function_name}' has not been declared."
                )

            function = self.functions[function_name]
            arguments = node["arguments"]
            parameters = function["parameters"]

            if len(arguments) != len(parameters):
                raise SemanticError(
                    f"Function '{function_name}' expects "
                    f"{len(parameters)} argument(s), "
                    f"but received {len(arguments)}."
                )

            for index, argument in enumerate(arguments):

                argument_type = self.analyze_expression(argument)
                parameter = parameters[index]

                self.check_assignment_type(
                    parameter["data_type"],
                    argument_type,
                    parameter["name"]
                )

            return function["return_type"] or "Unknown"

        if node_type == "MemberAccess":
            object_type = self.analyze_expression(node["object"])
            if object_type not in self.classes:
                raise SemanticError(
                    f"Invalid member access: '{object_type}' is not a class type."
                )
            return self.lookup_class_member(
                object_type, "attribute", node["member"]
            )["type"]

        if node_type == "ObjectCreation":
            class_name = node["class_name"]
            if class_name not in self.classes:
                raise SemanticError(
                    f"Class '{class_name}' has not been declared."
                )
            for argument in node["arguments"]:
                self.analyze_expression(argument)
            return class_name

        raise SemanticError(
            f"Unsupported expression node '{node_type}'."
        )

    # --------------------------------------------------
    # CONDITION VALIDATION
    # --------------------------------------------------

    def analyze_condition(self, condition):

        left_type = self.analyze_expression(condition["left"])
        right_type = self.analyze_expression(condition["right"])

        operator = condition["operator"]

        if operator == ">":

            numeric_types = {"Integer", "Float"}

            if left_type not in numeric_types or right_type not in numeric_types:
                raise SemanticError(
                    "The '>' operator requires numeric operands."
                )

        elif operator == "==":

            if not self.types_compatible(left_type, right_type):
                raise SemanticError(
                    "The '==' operator cannot compare "
                    f"{left_type} with {right_type}."
                )

        else:
            raise SemanticError(
                f"Unsupported comparison operator '{operator}'."
            )

    # --------------------------------------------------
    # FUNCTION REGISTRATION
    # --------------------------------------------------

    def register_classes(self, statements):
        """Register classes and their direct attributes and methods."""
        for statement in statements:
            if statement.get("type") != "ClassDeclaration":
                continue

            name = statement["name"]
            base = statement.get("base")
            if name in self.classes:
                self.errors.append(f"Class '{name}' has already been declared.")
                continue

            attributes = {}
            for attribute in statement["attributes"]:
                attr_name = attribute["name"]
                attr_type = attribute["data_type"]
                if attr_name in attributes:
                    self.errors.append(
                        f"Attribute '{attr_name}' has already been declared in class '{name}'."
                    )
                else:
                    attributes[attr_name] = {
                        "type": attr_type,
                        "initializer": attribute.get("initializer"),
                    }

            methods = {}
            for method in statement["methods"]:
                method_name = method["name"]
                if method_name in methods:
                    self.errors.append(
                        f"Method '{method_name}' has already been declared in class '{name}'."
                    )
                    continue
                methods[method_name] = {
                    "parameters": method["parameters"],
                    "return_type": None,
                    "node": method,
                }

            self.classes[name] = {
                "base": base,
                "attributes": attributes,
                "methods": methods,
                "node": statement,
            }

        # Validate bases and circular inheritance.
        for name, class_info in self.classes.items():
            base = class_info["base"]
            if base is None:
                continue
            if base not in self.classes:
                self.errors.append(
                    f"Class '{name}' cannot inherit from undefined class '{base}'."
                )

        for name in self.classes:
            if self._inheritance_cycle(name, set()):
                self.errors.append(
                    f"Circular inheritance detected in class '{name}'."
                )

        for name, class_info in self.classes.items():
            base = class_info["base"]
            if base is None:
                continue
            for method_name, method in class_info["methods"].items():
                try:
                    base_method = self.lookup_class_member(
                        base, "method", method_name
                    )
                except SemanticError:
                    continue
                if len(method["parameters"]) != len(base_method["parameters"]):
                    self.errors.append(
                        f"Method '{name}.{method_name}' must have the same "
                        f"parameter count as base method '{base}.{method_name}'."
                    )

    def _inheritance_cycle(self, class_name, visited):
        if class_name in visited:
            return True
        visited = set(visited)
        visited.add(class_name)
        base = self.classes[class_name]["base"]
        if base is None:
            return False
        if base not in self.classes:
            return False
        return self._inheritance_cycle(base, visited)

    def lookup_class_member(self, class_name, member_kind, member_name):
        """Resolve an inherited attribute or method."""
        current = class_name
        visited = set()
        while current is not None:
            if current in visited:
                raise SemanticError(
                    f"Circular inheritance detected for class '{class_name}'."
                )
            visited.add(current)
            if current not in self.classes:
                break
            class_info = self.classes[current]
            collection = (
                class_info["attributes"]
                if member_kind == "attribute"
                else class_info["methods"]
            )
            if member_name in collection:
                return collection[member_name]
            current = class_info["base"]

        kind = "attribute" if member_kind == "attribute" else "method"
        raise SemanticError(
            f"Undefined {kind} '{member_name}' in class '{class_name}'."
        )

    def register_functions(self, statements):
        """Register function signatures before analyzing statements."""

        for statement in statements:

            if statement.get("type") == "FunctionDeclaration":

                name = statement["name"]

                if name in self.functions:
                    self.errors.append(
                        f"Function '{name}' has already been declared."
                    )
                    continue

                parameters = statement["parameters"]
                parameter_names = set()

                valid = True

                for parameter in parameters:

                    if parameter["data_type"] not in self.DATA_TYPES:
                        self.errors.append(
                            f"Unsupported parameter type "
                            f"'{parameter['data_type']}' "
                            f"in function '{name}'."
                        )
                        valid = False

                    if parameter["name"] in parameter_names:
                        self.errors.append(
                            f"Duplicate parameter "
                            f"'{parameter['name']}' in function '{name}'."
                        )
                        valid = False

                    parameter_names.add(parameter["name"])

                if valid:
                    self.functions[name] = {
                        "parameters": parameters,
                        "return_type": None,
                        "node": statement
                    }

    # --------------------------------------------------
    # STATEMENT ANALYSIS
    # --------------------------------------------------

    def analyze_statement(self, statement):

        if statement is None:
            return

        statement_type = statement.get("type")

        if statement_type == "ClassDeclaration":
            if statement["name"] not in self.classes:
                return
            previous_class = self.current_class
            self.current_class = statement["name"]
            try:
                for attribute in statement["attributes"]:
                    attribute_type = attribute["data_type"]
                    initializer = attribute.get("initializer")
                    if initializer is not None:
                        actual = self.analyze_expression(initializer)
                        self.check_assignment_type(
                            attribute_type, actual, attribute["name"]
                        )

                for method in statement["methods"]:
                    self.analyze_statement(method)
            finally:
                self.current_class = previous_class
            return

        if statement_type == "MemberAssignment":
            object_type = self.analyze_expression(statement["object"])
            if object_type not in self.classes:
                raise SemanticError(
                    f"Cannot modify member '{statement['member']}': "
                    f"'{object_type}' is not a class type."
                )
            attribute = self.lookup_class_member(
                object_type, "attribute", statement["member"]
            )
            actual_type = self.analyze_expression(statement["value"])
            self.check_assignment_type(
                attribute["type"], actual_type, statement["member"]
            )
            return

        # Variable declaration
        if statement_type == "VariableDeclaration":

            name = statement["name"]
            data_type = statement["data_type"]

            self.declare_variable(name, data_type)

            initializer = statement.get("initializer")

            if initializer is not None:
                actual_type = self.analyze_expression(initializer)

                self.check_assignment_type(
                    data_type,
                    actual_type,
                    name
                )

                self.scopes[-1][name]["value"] = initializer

        # Variable assignment
        elif statement_type == "Assignment":

            name = statement["name"]
            variable = self.lookup_variable(name)

            actual_type = self.analyze_expression(statement["value"])

            self.check_assignment_type(
                variable["type"],
                actual_type,
                name
            )

            variable["value"] = statement["value"]

        # If statement
        elif statement_type == "IfStatement":

            self.analyze_condition(statement["condition"])

            self.analyze_block(statement["then_body"])

            if statement.get("else_body") is not None:
                self.analyze_block(statement["else_body"])

        # For loop
        elif statement_type == "ForLoop":

            self.enter_scope()

            try:
                self.analyze_statement(statement["initializer"])
                self.analyze_condition(statement["condition"])
                self.analyze_statement(statement["update"])
                self.analyze_block(statement["body"])

            finally:
                self.exit_scope()

        # Do-while loop
        elif statement_type == "DoWhileLoop":

            self.enter_scope()

            try:
                self.analyze_block(statement["body"])
                self.analyze_condition(statement["condition"])

            finally:
                self.exit_scope()

        # Function declaration
        elif statement_type == "FunctionDeclaration":

            name = statement["name"]
            if self.current_class is not None:
                function = self.lookup_class_member(
                    self.current_class, "method", name
                )
            else:
                if name not in self.functions:
                    return
                function = self.functions[name]

            previous_function = self.current_function
            self.current_function = name

            self.enter_scope()

            try:
                for parameter in function["parameters"]:
                    self.declare_variable(
                        parameter["name"],
                        parameter["data_type"]
                    )

                self.analyze_block(statement["body"])

            finally:
                self.exit_scope()
                self.current_function = previous_function

        # Return statement
        elif statement_type == "ReturnStatement":

            if self.current_function is None:
                raise SemanticError(
                    "'return' statement cannot appear outside a function."
                )

            value = statement.get("value")

            if value is None:
                return_type = "Void"
            else:
                return_type = self.analyze_expression(value)

            if self.current_class is not None:
                function = self.lookup_class_member(
                    self.current_class, "method", self.current_function
                )
            else:
                function = self.functions[self.current_function]
            previous_type = function["return_type"]

            if previous_type is None:
                function["return_type"] = return_type

            elif not self.types_compatible(previous_type, return_type):
                raise SemanticError(
                    f"Function '{self.current_function}' has inconsistent "
                    f"return types: {previous_type} and {return_type}."
                )

        # Expression statement
        elif statement_type == "ExpressionStatement":

            self.analyze_expression(statement["expression"])

        else:
            raise SemanticError(
                f"Unsupported statement type '{statement_type}'."
            )

    # --------------------------------------------------
    # BLOCK ANALYSIS
    # --------------------------------------------------

    def analyze_block(self, statements):

        self.enter_scope()

        try:
            for statement in statements:
                try:
                    self.analyze_statement(statement)

                except SemanticError as error:
                    self.errors.append(str(error))

        finally:
            self.exit_scope()

    # --------------------------------------------------
    # COMPLETE PROGRAM ANALYSIS
    # --------------------------------------------------

    def analyze(self, ast):

        self.errors = []
        self.scopes = [{}]
        self.functions = {}
        self.classes = {}
        self.current_class = None
        self.current_function = None

        if isinstance(ast, dict):
            statements = ast.get("statements", [])
            syntax_errors = ast.get("errors", [])
        else:
            statements = ast
            syntax_errors = []

        if syntax_errors:
            self.errors.extend(
                f"Syntax error: {error}"
                for error in syntax_errors
            )

        # Register classes and functions before statement analysis.
        self.register_classes(statements)
        self.register_functions(statements)

        # Analyze statements individually to continue after errors.
        for statement in statements:

            try:
                self.analyze_statement(statement)

            except SemanticError as error:
                self.errors.append(str(error))

        return {
            "success": len(self.errors) == 0,
            "errors": self.errors,
            "functions": self.functions,
            "global_symbols": self.scopes[0]
        }


# --------------------------------------------------
# CONVENIENCE FUNCTION
# --------------------------------------------------

def analyze_semantics(ast):

    analyzer = SemanticAnalyzer()
    return analyzer.analyze(ast)
