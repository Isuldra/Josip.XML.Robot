import os
import importlib
import sys
import traceback

# Debug: Sjekk tilstedeværelse av batch-fil
batch_path = os.path.abspath(os.path.join("suppliers", "essity", "batch_generate_essity.py"))
print(f"⏳ Sjekker at batch_generate_essity.py finnes: {batch_path} → {os.path.exists(batch_path)}")

def get_supplier_from_filename(filename):
    return filename.split("_")[0].lower()
import os, sys
print("🔍 sys.path:")
for p in sys.path:
    print("  ", p)
print("\n🔍 Directory listing suppliers/:")
for entry in os.listdir("suppliers"):
    print("  ", entry, "(dir)" if os.path.isdir(os.path.join("suppliers", entry)) else "")
print("\n🔍 Directory listing suppliers/essity/:")
for entry in os.listdir(os.path.join("suppliers","essity")):
    print("  ", entry)



def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    examples_dir = os.path.join(base_dir, "examples")

    # Kun base_dir på sys.path
    if base_dir not in sys.path:
        sys.path.insert(0, base_dir)

    for filename in os.listdir(examples_dir):
        if not filename.lower().endswith(".pdf"):
            continue

        supplier = get_supplier_from_filename(filename)
        print(f"\n📄 Processing {filename} for supplier '{supplier}'")

        module_path = f"suppliers.{supplier}.batch_generate_{supplier}"
        print(f"🧩 Trying to import: {module_path}")

        # Eksistens-sjekk
        module_file = os.path.abspath(os.path.join(base_dir, "suppliers", supplier, f"batch_generate_{supplier}.py"))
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

            pdf_path   = os.path.join(examples_dir, filename)
            excel_path = os.path.join(base_dir, "examples", "ODBC - Open Orders.xlsx")
            print(f"🚀 Running main()")
            main_func(pdf_path, excel_path)

        except ModuleNotFoundError as e:
            print(f"❌ No batch_generate script found for supplier '{supplier}'")
        except Exception as e:
            print(f"❌ Error processing {filename}: {e}")
            traceback.print_exc()

if __name__ == "__main__":
    main()
