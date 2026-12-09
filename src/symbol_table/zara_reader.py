
import re
import ast
from pathlib import Path

from symbol_table import SymbolTable


def read_zara_program(filename, table):

    # Open the Zara program
    with open(filename, "r", encoding="utf-8") as file:

        # Read each line
        for line_number, line in enumerate(file, start=1):

            # Remove spaces at the beginning and end
            line = line.strip()

            # Ignore empty lines and comments
            if not line or line.startswith("#"):
                continue

            # Match variable declarations
            pattern = (
                r"^(Integer|Float|String|Array|Stack)"
                r"\s+([a-zA-Z_]\w*)\s*=\s*(.+)$"
            )

            match = re.match(pattern, line)

            if match:

                data_type = match.group(1)
                name = match.group(2)
                value_text = match.group(3)

                try:
                    # Convert the value into a Python value
                    value = ast.literal_eval(value_text)

                    # Add the variable to the symbol table
                    table.add_symbol(name, data_type, value)

                except (ValueError, SyntaxError) as error:
                  print(f"Error on line {line_number}: {line}")
                  print(f"Reason: {error}")


if __name__ == "__main__":

    # Create a symbol table
    table = SymbolTable()

    # Locate the sample Zara program
    project_folder = Path(__file__).resolve().parents[2]

    program_path = (
        project_folder
        / "sample_programs"
        / "sample_zara_program.zara"
    )

    print("\nREADING ZARA PROGRAM")

    # Read and process the Zara file
    read_zara_program(program_path, table)

    # Display the resulting symbol table
    table.display_symbols()
