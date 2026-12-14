import re


class IntermediateCodeOptimizer:
    """A small TAC optimizer for constant folding, dead code and loop-invariant code."""

    ASSIGNMENT_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.+)$")
    BINARY_RE = re.compile(
        r"^(.+?)\s+([+\-*/])\s+(.+)$"
    )

    def _number(self, text):
        text = str(text).strip()
        if re.fullmatch(r"[+-]?\d+", text):
            return int(text)
        if re.fullmatch(r"[+-]?(?:\d+\.\d*|\d*\.\d+)", text):
            return float(text)
        return None

    def _format_number(self, value):
        if isinstance(value, float):
            return str(value)
        return str(value)

    def constant_folding(self, instructions):
        """Fold arithmetic on literals and already-known constant variables."""
        result = []
        constants = {}
        labels = {
            instruction.strip()[:-1]: index
            for index, instruction in enumerate(instructions)
            if instruction.strip().endswith(":")
        }
        loop_ranges = []
        loop_modified = {}

        for end_index, instruction in enumerate(instructions):
            back_edge = re.fullmatch(
                r"\s*goto\s+([A-Za-z0-9_]+)\s*", instruction
            )
            if not back_edge:
                continue
            start_index = labels.get(back_edge.group(1))
            if start_index is None or start_index >= end_index:
                continue
            modified = set()
            for loop_instruction in instructions[start_index:end_index + 1]:
                assignment = self.ASSIGNMENT_RE.match(loop_instruction.strip())
                if assignment:
                    modified.add(assignment.group(1))
            loop_ranges.append((start_index, end_index, modified))
            loop_modified[start_index] = modified

        for index, instruction in enumerate(instructions):
            text = instruction.strip()
            for start_index, modified in loop_modified.items():
                if index == start_index and text.endswith(":"):
                    for name in modified:
                        constants.pop(name, None)

            match = self.ASSIGNMENT_RE.match(text)
            if not match:
                result.append(text)
                continue

            target, rhs = match.groups()
            rhs = rhs.strip()
            inside_loop = any(
                start <= index <= end
                for start, end, _ in loop_ranges
            )
            modified_here = set()
            for start, end, modified in loop_ranges:
                if start <= index <= end:
                    modified_here.update(modified)
            if target in modified_here:
                result.append(text)
                constants.pop(target, None)
                continue
            parts = self.BINARY_RE.match(rhs)

            if parts:
                left, operator, right = (part.strip() for part in parts.groups())
                left_value = self._number(left)
                if left_value is None:
                    left_value = constants.get(left)
                right_value = self._number(right)
                if right_value is None:
                    right_value = constants.get(right)

                if left_value is not None and right_value is not None:
                    try:
                        if operator == "+":
                            value = left_value + right_value
                        elif operator == "-":
                            value = left_value - right_value
                        elif operator == "*":
                            value = left_value * right_value
                        elif operator == "/" and right_value != 0:
                            value = left_value / right_value
                        else:
                            value = None
                    except (ArithmeticError, OverflowError):
                        value = None

                    if value is not None:
                        folded = self._format_number(value)
                        result.append(f"{target} = {folded}")
                        constants[target] = value
                        continue

            literal = self._number(rhs)
            if literal is None:
                literal = constants.get(rhs)

            if literal is not None:
                folded = self._format_number(literal)
                result.append(f"{target} = {folded}")
                constants[target] = literal
            else:
                result.append(f"{target} = {rhs}")
                constants.pop(target, None)

        return result

    def _is_control_or_side_effect(self, instruction):
        return (
            instruction.startswith(("if", "goto ", "param ", "call ", "return"))
            or instruction.startswith("print")
            or " = call " in instruction
            or " = new " in instruction
            or instruction.endswith(":")
        )

    def dead_code_elimination(self, instructions):
        """Remove assignments that do not contribute to output or control flow."""
        live = set()
        keep = [False] * len(instructions)
        loop_instructions = set()

        labels = {
            instruction.strip()[:-1]: index
            for index, instruction in enumerate(instructions)
            if instruction.strip().endswith(":")
        }
        for index, instruction in enumerate(instructions):
            match = re.fullmatch(r"\s*goto\s+([A-Za-z0-9_]+)\s*", instruction)
            if match:
                target_index = labels.get(match.group(1))
                if target_index is not None and target_index < index:
                    loop_instructions.update(range(target_index, index + 1))

        for index in range(len(instructions) - 1, -1, -1):
            instruction = instructions[index].strip()

            if instruction.endswith(":"):
                keep[index] = True
                continue

            if instruction.startswith(("goto ", "if", "return", "print",
                                      "param ", "call ", "function ", "end function")):
                keep[index] = True
                words = re.findall(r"[A-Za-z_][A-Za-z0-9_.]*", instruction)
                for word in words:
                    if word not in {"if", "ifFalse", "goto", "call",
                                     "return", "print", "param", "function",
                                     "end"}:
                        live.add(word)
                continue

            match = self.ASSIGNMENT_RE.match(instruction)
            if match:
                target, rhs = match.groups()
                if " = call " in instruction or " = new " in instruction:
                    keep[index] = True
                    live.discard(target)
                    for identifier in re.findall(r"[A-Za-z_][A-Za-z0-9_.]*", rhs):
                        live.add(identifier)
                    continue
                if target in live or index in loop_instructions:
                    keep[index] = True
                    live.discard(target)
                    for identifier in re.findall(r"[A-Za-z_][A-Za-z0-9_.]*", rhs):
                        live.add(identifier)
                continue

            keep[index] = True

        result = [instruction for i, instruction in enumerate(instructions) if keep[i]]

        # Remove straight-line unreachable code after an unconditional goto.
        cleaned = []
        unreachable = False
        for instruction in result:
            text = instruction.strip()
            if text.endswith(":"):
                unreachable = False
                cleaned.append(text)
            elif unreachable:
                continue
            else:
                cleaned.append(text)
                if text.startswith("goto ") and not text.endswith(":"):
                    unreachable = True
        return cleaned

    def _loop_modified_variables(self, body):
        modified = set()
        for instruction in body:
            match = self.ASSIGNMENT_RE.match(instruction)
            if match:
                modified.add(match.group(1))
        return modified

    def loop_invariant_code_motion(self, instructions):
        """Move invariant pure TAC assignments immediately before simple loops."""
        result = list(instructions)
        i = 0
        while i < len(result):
            instruction = result[i].strip()
            if not instruction.endswith(":"):
                i += 1
                continue

            label = instruction[:-1]
            branch_index = next(
                (j for j in range(i + 1, len(result))
                 if result[j].strip().startswith("ifFalse ")),
                None,
            )
            if branch_index is None:
                i += 1
                continue

            end_match = re.search(r"goto\s+([A-Za-z0-9_]+)\s*$",
                                  result[branch_index].strip())
            if not end_match:
                i += 1
                continue
            end_label = end_match.group(1)

            end_index = next(
                (j for j in range(branch_index + 1, len(result))
                 if result[j].strip() == f"{end_label}:"),
                None,
            )
            if end_index is None:
                i += 1
                continue

            back_index = next(
                (j for j in range(branch_index + 1, end_index)
                 if result[j].strip() == f"goto {label}"),
                None,
            )
            if back_index is None:
                i += 1
                continue

            body = [
                item.strip()
                for item in result[branch_index + 1:back_index]
            ]
            modified = self._loop_modified_variables(body)
            for identifier in re.findall(
                r"[A-Za-z_][A-Za-z0-9_.]*",
                result[branch_index].strip(),
            ):
                if identifier not in {"ifFalse", "goto"}:
                    modified.add(identifier)

            movable = []
            delete_indexes = set()
            for j in range(branch_index + 1, back_index):
                match = self.ASSIGNMENT_RE.match(result[j].strip())
                if not match:
                    continue
                target, rhs = match.groups()
                operands = re.findall(r"[A-Za-z_][A-Za-z0-9_.]*", rhs)
                if (
                    (target.startswith("t") or target not in modified)
                    and not any(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.]*", op)
                                and op in modified for op in operands)
                    and re.match(r"^.+\s[+\-*/]\s.+$", rhs)
                    and not any(word in rhs for word in ("call", "new"))
                ):
                    movable.append(result[j].strip())
                    delete_indexes.add(j)

            if movable:
                for j in sorted(delete_indexes, reverse=True):
                    result.pop(j)
                result[i:i] = movable
                i = i + len(movable) + 1
            else:
                i += 1

        return result

    def optimize(self, instructions):
        """Apply all optimization passes in the integrated pipeline order."""
        folded = self.constant_folding(instructions)
        without_dead_code = self.dead_code_elimination(folded)
        return self.loop_invariant_code_motion(without_dead_code)
