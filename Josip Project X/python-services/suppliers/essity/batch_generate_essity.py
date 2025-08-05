import os
from suppliers.essity.pdf_reader import les_pdf_med_pdfplumber_eller_pypdf2
from suppliers.essity.essity import EssityParser
from suppliers.essity.generate_xml import generer_xml

def main(pdf_path: str, excel_path: str):
    # 1) Les PDF
    tekst = les_pdf_med_pdfplumber_eller_pypdf2(pdf_path, metode="pdfplumber")

    # 2) Parse med Excel
    parser = EssityParser()
    parsed = parser.parse(tekst, excel_path)

    # 3) Lag output-mappe ved siden av PDF
    output_dir = os.path.join(os.path.dirname(pdf_path), "output")
    os.makedirs(output_dir, exist_ok=True)

    # 4) Skriv XML
    output_filename = f"{parsed['rekvnr']}_essity.xml"
    output_path = os.path.join(output_dir, output_filename)
    generer_xml(parsed, excel_path, output_path)

    print(f"✅ Ferdig: {output_path}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 3:
        print("Usage: python batch_generate_essity.py <pdf_path> <excel_path>")
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
