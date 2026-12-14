from src.lexer.lexer import tokenize
from src.parser.parser import Parser
from src.intermediate_code.tac_generator import TACGenerator
from src.code_generator.machine_code_generator import MachineCodeGenerator
from src.intermediate_code.optimizer import IntermediateCodeOptimizer


source_code = """
Integer result = 10 - 2 * 3
print(result)
"""

# Stage 1: Lexical analysis
tokens = tokenize(source_code)

# Stage 2: Syntax analysis
ast = Parser(tokens).parse()

# Stage 3: Three-address code generation
tac_generator = TACGenerator()
tac = tac_generator.generate(ast)

# Stage 4: Optimize the TAC while retaining the original for comparison.
optimized_tac = IntermediateCodeOptimizer().optimize(tac)

# Stage 5: Machine-code-style generation uses optimized TAC.
machine_generator = MachineCodeGenerator()
machine_code = machine_generator.generate(optimized_tac)

print("\nZARA SOURCE CODE")
print("----------------")
print(source_code)

print("\nTHREE-ADDRESS CODE")
print("------------------")
for instruction in tac:
    print(instruction)

print("\nOPTIMIZED THREE-ADDRESS CODE")
print("----------------------------")
for instruction in optimized_tac:
    print(instruction)

print("\nGENERATED ASSEMBLY")
print("-----------------")
for instruction in machine_code:
    print(instruction)
