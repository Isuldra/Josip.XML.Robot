import importlib

def load_parser(supplier_name: str):
    """
    Laster parser for gitt leverandør dynamisk fra suppliers-mappen.
    Eksempel:
        supplier_name = 'norgesplaster'
        -> importerer suppliers.norgesplaster.norgesplaster
    Forutsetter at parserfunksjonen heter 'parse' i leverandørens modul.
    """
    module_path = f"suppliers.{supplier_name.lower()}.{supplier_name.lower()}"
    try:
        module = importlib.import_module(module_path)
    except ModuleNotFoundError:
        raise ImportError(f"No parser defined for supplier: {supplier_name}")
    
    if not hasattr(module, "parse"):
        raise AttributeError(f"The parser module '{module_path}' does not have a 'parse' function.")
    
    return module.parse
