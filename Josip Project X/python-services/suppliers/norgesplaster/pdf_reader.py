import pdfplumber
from PyPDF2 import PdfReader

def les_pdf_med_pdfplumber_eller_pypdf2(pdf_path, metode="pdfplumber"):
    if metode == "pdfplumber":
        with pdfplumber.open(pdf_path) as pdf:
            texts = [page.extract_text() for page in pdf.pages]
        return "\n".join(texts)
    elif metode == "pypdf2":
        reader = PdfReader(pdf_path)
        texts = []
        for page in reader.pages:
            texts.append(page.extract_text())
        return "\n".join(texts)
    else:
        raise ValueError(f"Ukjent metode for pdf-lesing: {metode}")
