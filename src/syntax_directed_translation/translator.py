
class SyntaxDirectedTranslator:
    """
    Performs syntax-directed translation on the Zara AST.

    Each AST node is translated using its type and attributes.
    """

    def __init__(self):
        self.output = []

    def translate(self, ast):
        """Translate a complete Zara AST."""
        self.output = []

        if not isinstance(ast, dict):
            raise ValueError("AST must be a dictionary.")

        if ast.get("errors"):
            raise ValueError("Cannot translate an AST containing syntax errors.")

        statements = ast.get("statements", [])

        for statement in statements:
            self.translate_statement(statement)

        return self.output

    def translate_statement(self, node):
        """Apply translation rules to statement nodes."""
        node_type = node.get("type")

        if node_type == "VariableDeclaration":
            data_type = node["data_type"]
            name = node["name"]

            self.output.append(f"DECLARE {data_type} {name}")

            if node.get("initializer") is not None:
                value = self.translate_expression(node["initializer"])
                self.output.append(f"{name} = {value}")

        elif node_type == "Assignment":
            name = node["name"]
            value = self.translate_expression(node["value"])
            self.output.append(f"{name} = {value}")

        elif node_type == "ExpressionStatement":
            self.translate_expression(node["expression"])

        elif node_type == "ReturnStatement":
            value = node.get("value")

            if value is None:
                self.output.append("RETURN")
            else:
                self.output.append(
                    f"RETURN {self.translate_expression(value)}"
                )

        elif node_type == "IfStatement":
            condition = self.translate_expression(node["condition"])
            self.output.append(f"IF {condition}")

            for statement in node["then_body"]:
                self.translate_statement(statement)

            if node.get("else_body") is not None:
                self.output.append("ELSE")

                for statement in node["else_body"]:
                    self.translate_statement(statement)

            self.output.append("END_IF")

        elif node_type == "ForLoop":
            self.output.append("FOR")

            self.translate_statement(node["initializer"])
            condition = self.translate_expression(node["condition"])
            self.output.append(f"CONDITION {condition}")

            for statement in node["body"]:
                self.translate_statement(statement)

            self.translate_statement(node["update"])
            self.output.append("END_FOR")

        elif node_type == "DoWhileLoop":
            self.output.append("DO")

            for statement in node["body"]:
                self.translate_statement(statement)

            condition = self.translate_expression(node["condition"])
            self.output.append(f"WHILE {condition}")

        elif node_type == "FunctionDeclaration":
            name = node["name"]
            parameters = node["parameters"]

            parameter_names = ", ".join(
                f"{p['data_type']} {p['name']}" for p in parameters
            )

            self.output.append(f"FUNCTION {name}({parameter_names})")

            for statement in node["body"]:
                self.translate_statement(statement)

            self.output.append("END_FUNCTION")

        else:
            raise ValueError(
                f"Unsupported statement type: {node_type}"
            )

    def translate_expression(self, node):
        """Apply translation rules to expression nodes."""
        node_type = node.get("type")

        if node_type == "Literal":
            return str(node["value"])

        elif node_type == "Identifier":
            return node["name"]

        elif node_type == "BinaryExpression":
            left = self.translate_expression(node["left"])
            right = self.translate_expression(node["right"])
            operator = node["operator"]

            return f"{left} {operator} {right}"

        elif node_type == "Comparison":
            left = self.translate_expression(node["left"])
            right = self.translate_expression(node["right"])
            operator = node["operator"]

            return f"{left} {operator} {right}"

        elif node_type == "ArrayLiteral":
            elements = [
                self.translate_expression(element)
                for element in node["elements"]
            ]

            return "[" + ", ".join(elements) + "]"

        elif node_type == "CallExpression":
            callee = self.translate_expression(node["callee"])

            arguments = [
                self.translate_expression(argument)
                for argument in node["arguments"]
            ]

            return f"{callee}({', '.join(arguments)})"

        elif node_type == "MemberAccess":
            obj = self.translate_expression(node["object"])
            return f"{obj}.{node['member']}"

        else:
            raise ValueError(
                f"Unsupported expression type: {node_type}"
            )
