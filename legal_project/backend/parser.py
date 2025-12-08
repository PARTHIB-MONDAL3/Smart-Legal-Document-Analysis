import pdfplumber
import docx2txt
import os

def extract_pdf(path):
    text = ""
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + "\n"
    return text

def extract_docx(path):
    return docx2txt.process(path)

def extract_text(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":
        return extract_pdf(path)
    if ext in [".docx"]:
        return extract_docx(path)
    raise ValueError("Unsupported file format")
