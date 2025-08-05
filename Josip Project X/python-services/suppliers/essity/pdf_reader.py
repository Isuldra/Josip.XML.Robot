import pdfplumber
import PyPDF2

def les_pdf_med_pdfplumber_eller_pypdf2(pdf_path: str, metode="pdfplumber") -> str:
    if metode == "pdfplumber":
        try:
            with pdfplumber.open(pdf_path) as pdf:
                return "\n".join(page.extract_text() for page in pdf.pages)
        except:
            metode = "pypdf2"
    if metode == "pypdf2":
        with open(pdf_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            return "\n".join(page.extract_text() for page in reader.pages)
    raise ValueError(f"Ukjent metode: {metode}")
