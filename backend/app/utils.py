import fitz  # PyMuPDF
from docx import Document

def parse_document(path):
    if path.endswith('.docx'):
        doc = Document(path)
        text = "\n".join([p.text for p in doc.paragraphs])
    elif path.endswith('.pdf'):
        text = ""
        try:
            pdf = fitz.open(path)
            for page in pdf:
                text += page.get_text()
            pdf.close()  # Make sure to close the PDF
        except Exception as e:
            text = f"Error reading PDF: {str(e)}"
    else:
        text = "Unsupported file format"
    
    return {
        'raw text': text
    }
