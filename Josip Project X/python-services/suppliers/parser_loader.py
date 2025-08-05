import importlib

def load_parser(supplier_name: str):
    """
    Dynamically load parser module for the given supplier.
    """
    module_name = f"suppliers.{supplier_name.lower()}"
    try:
        module = importlib.import_module(module_name)
        return module
    except ImportError as e:
        raise ValueError(f"No parser defined for supplier: {supplier_name}. Details: {e}")
