import os
import pandas as pd
from suppliers.norgesplaster.norgesplaster import NorgesplasterParser
from suppliers.norgesplaster.pdf_reader import les_pdf_med_pdfplumber_eller_pypdf2
from suppliers.norgesplaster.generate_xml import generer_xml

def count_open_order_lines(excel_path, purchase_order_number):
    df = pd.read_excel(excel_path)
    df_filtered = df[df["OneMedBestNr"] == int(purchase_order_number)]
    return len(df_filtered), df_filtered

def main(pdf_path, excel_path):
    # Sett base_dir som rotmappen ai_xml_tool
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    examples_dir = os.path.join(base_dir, "examples")
    output_dir = os.path.join(examples_dir, "output")

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    filename = os.path.basename(pdf_path)
    print(f"Processing file: {filename}")

    try:
        pdf_text = les_pdf_med_pdfplumber_eller_pypdf2(pdf_path, metode="pdfplumber")
        parser = NorgesplasterParser()
        parsed = parser.parse(pdf_text, excel_path)

        expected_count, _ = count_open_order_lines(excel_path, parsed["rekvnr"])

        # Her kan fallback med pypdf2 legges til hvis ønskelig

        output_filename = f"{parsed['rekvnr']}_norgesplaster_output.xml"
        output_path = os.path.join(output_dir, output_filename)

        generer_xml(parsed, excel_path, output_path)
    except Exception as e:
        print(f"❌ Error processing {filename}: {e}")
    else:
        print(f"✅ Finished generating: {output_path}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) >= 3:
        main(sys.argv[1], sys.argv[2])
    else:
        print("Usage: python batch_generate_norgesplaster.py <pdf_path> <excel_path>")
