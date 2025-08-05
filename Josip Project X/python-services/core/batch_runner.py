import os
import importlib
import sys
import traceback
import asyncio
from typing import Dict, Any, Optional

# Debug: Check presence of batch file
batch_path = os.path.abspath(os.path.join("suppliers", "essity", "batch_generate_essity.py"))
print(f"⏳ Checking that batch_generate_essity.py exists: {batch_path} → {os.path.exists(batch_path)}")

def get_supplier_from_filename(filename):
    """
    Extract supplier name from filename using the rules engine.
    Power Automate handles the naming, batch run selects the correct supplier folder.
    """
    from supplier_rules import identify_supplier
    
    # Use the rules engine to identify supplier from filename
    supplier = identify_supplier(filename=filename)
    
    if not supplier:
        raise ValueError(f"Could not identify supplier from filename: {filename}")
    
    return supplier

def setup_environment():
    """Setup the Python environment for supplier processing"""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(base_dir)
    
    # Add parent directory to sys.path for imports
    if parent_dir not in sys.path:
        sys.path.insert(0, parent_dir)
    
    print("🔍 sys.path:")
    for p in sys.path:
        print("  ", p)
    
    print("\n🔍 Directory listing suppliers/:")
    suppliers_dir = os.path.join(parent_dir, "suppliers")
    if os.path.exists(suppliers_dir):
        for entry in os.listdir(suppliers_dir):
            print("  ", entry, "(dir)" if os.path.isdir(os.path.join(suppliers_dir, entry)) else "")
    
    print("\n🔍 Directory listing suppliers/essity/:")
    essity_dir = os.path.join(suppliers_dir, "essity")
    if os.path.exists(essity_dir):
        for entry in os.listdir(essity_dir):
            print("  ", entry)

def process_single_document(file_path: str, supplier: str, output_format: str = "xml") -> Dict[str, Any]:
    """Process a single document using the existing supplier processing system"""
    try:
        setup_environment()
        
        # Get supplier from filename if not provided
        if not supplier:
            filename = os.path.basename(file_path)
            supplier = get_supplier_from_filename(filename)
        
        print(f"\n📄 Processing {file_path}")
        print(f"🏭 Detected supplier: '{supplier}' from filename")
        print(f"📁 Using supplier folder: suppliers/{supplier}/")
        
        # Get supplier processing info
        from supplier_rules import get_supplier_processing_info
        supplier_info = get_supplier_processing_info(supplier)
        print(f"📦 Supplier package: {supplier_info['directory']}")
        print(f"🔧 Batch script: {supplier_info['batch_script']}")
        print(f"🔧 Parser script: {supplier_info['parser_script']}")
        
        # Import the supplier's batch processing module
        module_path = f"suppliers.{supplier}.batch_generate_{supplier}"
        print(f"🧩 Trying to import: {module_path}")
        
        # Check if module exists
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        module_file = os.path.join(base_dir, "suppliers", supplier, f"batch_generate_{supplier}.py")
        print(f"📂 Existence check: {module_file} → {os.path.exists(module_file)}")
        
        if not os.path.exists(module_file):
            raise FileNotFoundError(f"Batch processing module not found for supplier '{supplier}'")
        
        # Import the module
        module = importlib.import_module(module_path)
        print(f"✅ Import successful: {module_path}")
        
        # Get the main function
        main_func = getattr(module, "main", None)
        if not callable(main_func):
            raise AttributeError(f"Main function not found in {module_path}")
        
        # Find Excel file for reference data
        excel_path = os.path.join(base_dir, "data", "input", "ODBC - Open Orders.xlsx")
        if not os.path.exists(excel_path):
            # Fallback to examples directory
            excel_path = os.path.join(base_dir, "data", "examples", "ODBC - Open Orders.xlsx")
            if not os.path.exists(excel_path):
                excel_path = None  # Make it optional
        
        print(f"🚀 Running main() with PDF: {file_path}, Excel: {excel_path}")
        
        # Call the supplier's main function
        result = main_func(file_path, excel_path)
        
        # Generate output filename
        base_name = os.path.splitext(os.path.basename(file_path))[0]
        output_filename = f"{base_name}_processed.{output_format}"
        
        return {
            "status": "completed",
            "output_file": output_filename,
            "supplier": supplier,
            "input_file": os.path.basename(file_path),
            "result": result
        }
        
    except Exception as e:
        print(f"❌ Error processing {file_path}: {e}")
        traceback.print_exc()
        return {
            "status": "failed",
            "error": str(e),
            "supplier": supplier,
            "input_file": os.path.basename(file_path)
        }

async def process_batch_directory(input_dir: str, supplier: str, output_format: str = "xml") -> Dict[str, Any]:
    """Process all documents in a directory"""
    try:
        setup_environment()
        
        results = []
        processed_count = 0
        failed_count = 0
        
        # Process all PDF files in the directory
        for filename in os.listdir(input_dir):
            if not filename.lower().endswith(".pdf"):
                continue
            
            file_path = os.path.join(input_dir, filename)
            result = process_single_document(file_path, supplier, output_format)
            
            if result["status"] == "completed":
                processed_count += 1
            else:
                failed_count += 1
            
            results.append(result)
        
        return {
            "status": "completed",
            "total_files": len(results),
            "processed_files": processed_count,
            "failed_files": failed_count,
            "results": results
        }
        
    except Exception as e:
        print(f"❌ Error in batch processing: {e}")
        traceback.print_exc()
        return {
            "status": "failed",
            "error": str(e)
        }

def main():
    """Main function for command-line usage"""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    examples_dir = os.path.join(base_dir, "..", "data", "examples")
    
    setup_environment()
    
    # Process all PDF files in examples directory
    for filename in os.listdir(examples_dir):
        if not filename.lower().endswith(".pdf"):
            continue
        
        supplier = get_supplier_from_filename(filename)
        print(f"\n📄 Processing {filename}")
        print(f"🏭 Detected supplier: '{supplier}' from filename")
        print(f"📁 Using supplier folder: suppliers/{supplier}/")
        
        module_path = f"suppliers.{supplier}.batch_generate_{supplier}"
        print(f"🧩 Trying to import: {module_path}")
        
        # Check if module exists
        module_file = os.path.abspath(os.path.join(base_dir, "..", "suppliers", supplier, f"batch_generate_{supplier}.py"))
        print(f"📂 Existence check: {module_file} → {os.path.exists(module_file)}")
        
        try:
            module = importlib.import_module(module_path)
            print(f"✅ Import successful: {module_path}")
            
            attrs = dir(module)
            print(f"📦 Module attributes: {attrs}")
            
            main_func = getattr(module, "main", None)
            if not callable(main_func):
                print(f"❌ 'main' not callable in {module_path}")
                continue
            
            pdf_path = os.path.join(examples_dir, filename)
            excel_path = os.path.join(base_dir, "data", "input", "ODBC - Open Orders.xlsx")
            if not os.path.exists(excel_path):
                excel_path = os.path.join(examples_dir, "ODBC - Open Orders.xlsx")
            print(f"🚀 Running main()")
            main_func(pdf_path, excel_path)
            
        except ModuleNotFoundError as e:
            print(f"❌ No batch_generate script found for supplier '{supplier}'")
        except Exception as e:
            print(f"❌ Error processing {filename}: {e}")
            traceback.print_exc()

if __name__ == "__main__":
    main()
