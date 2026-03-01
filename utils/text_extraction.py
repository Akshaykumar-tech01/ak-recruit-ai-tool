import docx
from pdfminer.high_level import extract_text


def extract_pdf(file_path):
    try:
        return extract_text(file_path)
    except:
        return ""


def extract_docx(file_path):
    try:
        doc = docx.Document(file_path)
        return " ".join([para.text for para in doc.paragraphs])
    except:
        return ""
