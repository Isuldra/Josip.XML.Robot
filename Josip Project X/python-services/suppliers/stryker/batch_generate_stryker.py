import os
from suppliers.stryker.stryker import StrykerParser
from suppliers.stryker.pdf_reader import read_pdf_text
from suppliers.stryker.generate_xml import generate_xml

def main(pdf_path, excel_path):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.abspath(os.path.join(base_dir, "..", "..", "examples", "output"))
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    filename = os.path.basename(pdf_path)
    print(f"Processing file: {filename}")

    pdf_text = read_pdf_text(pdf_path)
    parser = StrykerParser()
    parsed = parser.parse(pdf_text, excel_path)

    output_filename = f"{parsed['rekvnr']}_stryker_output.xml"
    output_path = os.path.join(output_dir, output_filename)

    generate_xml(parsed, output_path)

    print(f"Finished generating XML: {output_path}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 3:
        print("Usage: python batch_generate_stryker.py <pdf_path> <excel_path>")
    else:
        main(sys.argv[1], sys.argv[2])
