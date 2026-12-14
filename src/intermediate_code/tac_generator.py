
class TACGenerator:
    """
    Generates Three-Address Code (TAC) from the Zara AST.
    """

    def __init__(self):
        self.instructions = []
        self.temp_count = 0
        self.label_count = 0

    def new_temp(self):
        """Generate a unique temporary variable."""
        self.temp_count += 1
        return f"t{self.temp_count}"

    def new_label(self):
        """Generate a unique control-flow label."""
        self.label_count += 1
        return f"L{self.label_count}"

    def generate(self, ast):
        """Generate TAC for a complete Zara program."""
        self.instructions = []
        self.temp_count = 0
        self.label_count = 0

        if not isinstance(ast, dict):
            raise ValueError("AST must be a dictionary.")

        if ast.get("errors"):
            raise ValueError("Cannot generate TAC from an invalid AST.")

        statements = ast.get("statements")

        if not isinstance(statements, list):
            raise ValueError("AST must contain a statements list.")

        for statement in statements:
            self.generate_statement(statement)

        return self.instructions

    def generate_statement(self, node):
        """Generate TAC for an individual statement."""

        if not isinstance(node, dict):
            raise ValueError("Invalid statement node.")

        node_type = node.get("type")

        if node_type == "VariableDeclaration":
            name = node["name"]
            initializer = node.get("initializer")

            if initializer is not None:
                value = self.generate_expression(initializer)
                self.instructions.append(f"{name} = {value}")

        elif node_type == "Assignment":
            value = self.generate_expression(node["value"])
            self.instructions.append(f"{node['name']} = {value}")

        elif node_type == "MemberAssignment":
            value = self.generate_expression(node["value"])
            object_value = self.generate_expression(node["object"])
            self.instructions.append(
                f"{object_value}.{node['member']} = {value}"
            )

        elif node_type == "ExpressionStatement":
            self.generate_expression(node["expression"])

        elif node_type == "ReturnStatement":
            value = node.get("value")

            if value is None:
                self.instructions.append("return")
            else:
                result = self.generate_expression(value)
                self.instructions.append(f"return {result}")

        elif node_type == "IfStatement":
            condition = self.generate_expression(node["condition"])
            else_body = node.get("else_body")

            if else_body is None:
                end_label = self.new_label()

                self.instructions.append(
                    f"ifFalse {condition} goto {end_label}"
                )

                for statement in node["then_body"]:
                    self.generate_statement(statement)

                self.instructions.append(f"{end_label}:")

            else:
                else_label = self.new_label()
                end_label = self.new_label()

                self.instructions.append(
                    f"ifFalse {condition} goto {else_label}"
                )

                for statement in node["then_body"]:
                    self.generate_statement(statement)

                self.instructions.append(f"goto {end_label}")
                self.instructions.append(f"{else_label}:")

                for statement in else_body:
                    self.generate_statement(statement)

                self.instructions.append(f"{end_label}:")

        elif node_type == "ForLoop":
            self.generate_statement(node["initializer"])

            start_label = self.new_label()
            end_label = self.new_label()

            self.instructions.append(f"{start_label}:")

            condition = self.generate_expression(node["condition"])

            self.instructions.append(
                f"ifFalse {condition} goto {end_label}"
            )

            for statement in node["body"]:
                self.generate_statement(statement)

            self.generate_statement(node["update"])

            self.instructions.append(f"goto {start_label}")
            self.instructions.append(f"{end_label}:")

        elif node_type == "DoWhileLoop":
            start_label = self.new_label()

            self.instructions.append(f"{start_label}:")

            for statement in node["body"]:
                self.generate_statement(statement)

            condition = self.generate_expression(node["condition"])

            self.instructions.append(
                f"if {condition} goto {start_label}"
            )

        elif node_type == "FunctionDeclaration":
            parameters = ", ".join(
                parameter["name"]
                for parameter in node["parameters"]
            )

            self.instructions.append(
                f"function {node['name']}({parameters})"
            )

            for statement in node["body"]:
                self.generate_statement(statement)

            self.instructions.append("end function")

        elif node_type == "ClassDeclaration":
            self.instructions.append(f"class {node['name']}")
            if node.get("base"):
                self.instructions[-1] += f" extends {node['base']}"

            for attribute in node["attributes"]:
                name = attribute["name"]
                data_type = attribute["data_type"]
                self.instructions.append(f"attribute {name}: {data_type}")
                if attribute.get("initializer") is not None:
                    value = self.generate_expression(attribute["initializer"])
                    self.instructions.append(f"{name} = {value}")

            for method in node["methods"]:
                self.generate_statement(method)

            self.instructions.append(f"end class {node['name']}")

        else:
            raise ValueError(
                f"Unsupported statement type: {node_type}"
            )

    def generate_expression(self, node):
        """Generate TAC for an expression and return its result."""

        if not isinstance(node, dict):
            raise ValueError("Invalid expression node.")

        node_type = node.get("type")

        if node_type == "Literal":
            return str(node["value"])

        elif node_type == "Identifier":
            return node["name"]

        elif node_type in ("BinaryExpression", "Comparison"):
            left = self.generate_expression(node["left"])
            right = self.generate_expression(node["right"])

            temp = self.new_temp()

            self.instructions.append(
                f"{temp} = {left} {node['operator']} {right}"
            )

            return temp

        elif node_type == "ArrayLiteral":
            elements = [
                self.generate_expression(element)
                for element in node["elements"]
            ]

            temp = self.new_temp()

            self.instructions.append(
                f"{temp} = [{', '.join(elements)}]"
            )

            return temp

        elif node_type == "CallExpression":
            callee = node["callee"]
            if not isinstance(callee, dict):
                raise ValueError("Invalid call expression callee.")

            if callee.get("type") == "Identifier":
                function_name = callee["name"]
            elif callee.get("type") == "MemberAccess":
                object_name = self.generate_expression(callee["object"])
                function_name = f"{object_name}.{callee['member']}"
            else:
                raise ValueError("Unsupported TAC call expression callee.")

            arguments = [
                self.generate_expression(argument)
                for argument in node["arguments"]
            ]

            # Pass arguments before executing the function call.
            for argument in arguments:
                self.instructions.append(f"param {argument}")

            temp = self.new_temp()

            self.instructions.append(
                f"{temp} = call {function_name}, {len(arguments)}"
            )

            return temp

        elif node_type == "MemberAccess":
            object_name = self.generate_expression(node["object"])
            temp = self.new_temp()
            self.instructions.append(
                f"{temp} = {object_name}.{node['member']}"
            )
            return temp

        elif node_type == "ObjectCreation":
            arguments = [
                self.generate_expression(argument)
                for argument in node["arguments"]
            ]
            for argument in arguments:
                self.instructions.append(f"param {argument}")
            temp = self.new_temp()
            self.instructions.append(
                f"{temp} = new {node['class_name']}, {len(arguments)}"
            )
            return temp

        else:
            raise ValueError(
                f"Unsupported expression type: {node_type}"
            )
