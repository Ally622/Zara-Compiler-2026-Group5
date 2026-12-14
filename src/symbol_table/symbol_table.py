
class SymbolTable:

    # Initialize an empty symbol table
    def __init__(self):
        self.symbols = {}
        self.classes = {}

    def add_class(self, name, base=None, attributes=None, methods=None):
        """Register a Zara class and its direct members."""
        if name in self.classes:
            print("Error: Class already exists.")
            return False
        self.classes[name] = {
            "base": base,
            "attributes": attributes or {},
            "methods": methods or {},
        }
        return True

    def lookup_class(self, name):
        return self.classes.get(name)

    # Check whether a data type is supported and its value is valid
    def is_valid_type(self, data_type, value):

        type_mapping = {
            "Integer": int,
            "Float": float,
            "String": str,
            "Array": list,
            "Stack": list
        }

        # Check whether the data type is supported
        if data_type not in type_mapping:
            return False

        # Ensure Boolean values are not accepted as Integers
        if data_type == "Integer":
            return type(value) == int

        # Check whether the value matches the required type
        return isinstance(value, type_mapping[data_type])

    # Add a new symbol to the symbol table
    def add_symbol(self, name, data_type, value):

        # Check if the variable already exists
        if name in self.symbols:
            print("Error: Variable already exists.")
            return False

        # Validate the data type and value
        if not self.is_valid_type(data_type, value):
            print("Error: Invalid data type or value.")
            return False

        # Store the variable information
        self.symbols[name] = {
            "type": data_type,
            "value": value
        }

        print("Symbol added successfully.")
        return True

    # Update an existing symbol
    def update_symbol(self, name, new_value):

        # Check whether the variable exists
        if name not in self.symbols:
            print("Error: Variable does not exist.")
            return False

        # Get the existing data type
        data_type = self.symbols[name]["type"]

        # Check whether the new value matches the data type
        if not self.is_valid_type(data_type, new_value):
            print("Error: New value does not match variable type.")
            return False

        # Update the variable value
        self.symbols[name]["value"] = new_value

        print("Symbol updated successfully.")
        return True

    # Search for a symbol
    def search_symbol(self, name):

        if name in self.symbols:
            print("Symbol found:", name)
            return True

        print("Symbol not found.")
        return False

    # Retrieve information about a symbol
    def retrieve_symbol(self, name):

        if name in self.symbols:
            return self.symbols[name]

        return None

    # Display all symbols in the symbol table
    def display_symbols(self):

        print("\n========== ZARA SYMBOL TABLE ==========")

        if not self.symbols:
            print("The symbol table is empty.")
            return

        for name, details in self.symbols.items():

            print(
                "Name:", name,
                "| Type:", details["type"],
                "| Value:", details["value"]
            )

        print("=======================================")


# ==========================================
# TESTING THE ZARA SYMBOL TABLE
# ==========================================

if __name__ == "__main__":

    # Create a symbol table object
    table = SymbolTable()

    print("\nADDING SYMBOLS")

    # Add variables of different data types
    table.add_symbol("age", "Integer", 20)
    table.add_symbol("marks", "Float", 85.5)
    table.add_symbol("name", "String", "Alisha")
    table.add_symbol("scores", "Array", [70, 80, 90])
    table.add_symbol("history", "Stack", [10, 20, 30])

    # Display all symbols
    table.display_symbols()

    print("\nSEARCHING FOR SYMBOLS")

    # Search for an existing variable
    table.search_symbol("age")

    # Search for a variable that does not exist
    table.search_symbol("height")

    print("\nUPDATING SYMBOLS")

    # Update an existing variable
    table.update_symbol("age", 21)

    print("\nRETRIEVING SYMBOLS")

    # Retrieve information about a variable
    print("Age information:", table.retrieve_symbol("age"))

    print("\nTESTING INVALID OPERATIONS")

    # Attempt to add a duplicate variable
    table.add_symbol("age", "Integer", 25)

    # Attempt to add an unsupported data type
    table.add_symbol("salary", "Boolean", True)

    # Attempt to add an incorrect value type
    table.add_symbol("price", "Float", "Hello")

    # Attempt to update a nonexistent variable
    table.update_symbol("height", 170)

    # Display the final symbol table
    table.display_symbols()
