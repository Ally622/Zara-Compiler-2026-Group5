
class MachineCodeGenerator:
    """
    Converts Zara Three-Address Code (TAC) into
    simplified register-based assembly instructions.

    This is an educational target instruction set,
    not native machine code for a physical processor.
    """

    def __init__(self):
        self.instructions = []
        self.register_count = 0
        self.variables = {}

    def new_register(self):
        """Allocate a temporary register."""
        self.register_count += 1
        return f"R{self.register_count}"

    def emit(self, instruction):
        """Append an instruction to the output."""
        self.instructions.append(instruction)

    def generate(self, tac_instructions):
        """Translate a complete TAC instruction list."""
        self.instructions = []
        self.register_count = 0
        self.variables = {}

        if not isinstance(tac_instructions, list):
            raise ValueError("TAC instructions must be a list.")

        for instruction in tac_instructions:
            self.translate_instruction(instruction)

        return self.instructions

    def load_operand(self, operand):
        """Load a constant or variable into a register."""
        if not isinstance(operand, str) or not operand:
            raise ValueError("Invalid operand.")

        register = self.new_register()

        try:
            int(operand)
            is_integer = True
        except ValueError:
            is_integer = False

        if is_integer:
            self.emit(f"LOADI {register}, {operand}")
        else:
            self.emit(f"LOAD {register}, {operand}")

        return register

    def translate_instruction(self, instruction):
        """Translate an individual TAC instruction."""

        if not isinstance(instruction, str):
            raise ValueError("Invalid TAC instruction.")

        instruction = instruction.strip()

        if not instruction:
            return

        # Labels
        if instruction.endswith(":"):
            self.emit(instruction)
            return

        # Unconditional jump
        if instruction.startswith("goto "):
            parts = instruction.split()

            if len(parts) != 2:
                raise ValueError(f"Invalid TAC instruction: {instruction}")

            self.emit(f"JMP {parts[1]}")
            return

        # Conditional jump: ifFalse condition goto label
        if instruction.startswith("ifFalse "):
            parts = instruction.split()

            if len(parts) != 4 or parts[2] != "goto":
                raise ValueError(f"Invalid TAC instruction: {instruction}")

            register = self.load_operand(parts[1])
            self.emit(f"JZ {register}, {parts[3]}")
            return

        # Conditional jump: if condition goto label
        if instruction.startswith("if "):
            parts = instruction.split()

            if len(parts) != 4 or parts[2] != "goto":
                raise ValueError(f"Invalid TAC instruction: {instruction}")

            register = self.load_operand(parts[1])
            self.emit(f"JNZ {register}, {parts[3]}")
            return

        # Function declaration
        if instruction.startswith("function "):
            self.emit(instruction.upper())
            return

        # Function end
        if instruction == "end function":
            self.emit("END")
            return

        # Return without a value
        if instruction == "return":
            self.emit("RET")
            return

        # Return with a value
        if instruction.startswith("return "):
            operand = instruction.split(" ", 1)[1]
            register = self.load_operand(operand)
            self.emit(f"RET {register}")
            return

        # Function parameters
        if instruction.startswith("param "):
            operand = instruction.split(" ", 1)[1]
            register = self.load_operand(operand)
            self.emit(f"PARAM {register}")
            return

        # Function calls
        if " = call " in instruction:
            destination, call_part = instruction.split(" = ", 1)
            parts = call_part.split()

            if (
                len(parts) != 3
                or parts[0] != "call"
                or not parts[1].endswith(",")
            ):
                raise ValueError(f"Invalid TAC instruction: {instruction}")

            function_name = parts[1][:-1]

            try:
                argument_count = int(parts[2])
            except ValueError:
                raise ValueError(
                    f"Invalid function argument count: {instruction}"
                )

            if argument_count < 0 or not function_name:
                raise ValueError(f"Invalid TAC instruction: {instruction}")

            register = self.new_register()

            self.emit(
                f"CALL {register}, {function_name}, {argument_count}"
            )
            self.emit(f"STORE {destination}, {register}")
            return

        # Assignment, arithmetic and comparison
        if " = " in instruction:
            destination, expression = instruction.split(" = ", 1)
            parts = expression.split()

            if not destination or not parts:
                raise ValueError(f"Invalid TAC instruction: {instruction}")

            # Simple assignment
            if len(parts) == 1:
                source = self.load_operand(parts[0])
                self.emit(f"MOV {destination}, {source}")
                return

            # Binary operation
            if len(parts) == 3:
                left = self.load_operand(parts[0])
                right = self.load_operand(parts[2])
                result = self.new_register()

                operators = {
                    "+": "ADD",
                    "-": "SUB",
                    "*": "MUL",
                    "/": "DIV",
                    ">": "CMPGT",
                    "==": "CMPEQ",
                }

                operator = parts[1]

                if operator not in operators:
                    raise ValueError(
                        f"Unsupported operator: {operator}"
                    )

                self.emit(
                    f"{operators[operator]} {result}, {left}, {right}"
                )
                self.emit(f"STORE {destination}, {result}")
                return

            raise ValueError(f"Invalid TAC expression: {instruction}")

        raise ValueError(
            f"Unsupported TAC instruction: {instruction}"
        )
