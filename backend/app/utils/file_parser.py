import fitz  # PyMuPDF
from docx import Document

def parse_text_file(path):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()

def parse_pdf(path):
    doc = fitz.open(path)
    text = ""
    for page in doc:
        text += page.get_text()
    return text

def parse_docx(path):
    doc = Document(path)
    text = ""
    for para in doc.paragraphs:
        text += para.text + "\n"
    return text

def parse_file(path, mime_type):
    if mime_type == "text/plain":
        return parse_text_file(path)
    elif mime_type == "application/pdf":
        return parse_pdf(path)
    elif mime_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
        return parse_docx(path)
    else:
        raise ValueError("Unsupported file type")
