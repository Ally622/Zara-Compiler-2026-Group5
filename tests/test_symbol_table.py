import sys
from pathlib import Path

# Locate the symbol_table module
project_folder = Path(__file__).resolve().parents[1]
symbol_table_folder = project_folder / "src" / "symbol_table"

sys.path.insert(0, str(symbol_table_folder))

from symbol_table import SymbolTable


def test_add_symbol():
    table = SymbolTable()

    result = table.add_symbol("age", "Integer", 20)

    assert result is not False
    assert table.search_symbol("age") is True

    print("PASS: Add symbol")


def test_search_symbol():
    table = SymbolTable()

    table.add_symbol("name", "String", "Alisha")

    assert table.search_symbol("name") is True
    assert table.search_symbol("height") is False

    print("PASS: Search symbol")


def test_update_symbol():
    table = SymbolTable()

    table.add_symbol("age", "Integer", 20)
    table.update_symbol("age", 21)

    symbol = table.retrieve_symbol("age")

    assert symbol["value"] == 21

    print("PASS: Update symbol")


def test_retrieve_symbol():
    table = SymbolTable()

    table.add_symbol("marks", "Float", 85.5)

    symbol = table.retrieve_symbol("marks")

    assert symbol["type"] == "Float"
    assert symbol["value"] == 85.5

    print("PASS: Retrieve symbol")


if __name__ == "__main__":
    test_add_symbol()
    test_search_symbol()
    test_update_symbol()
    test_retrieve_symbol()

    print("\nAll symbol table tests completed!")