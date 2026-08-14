from pypdf import PdfReader
import pdfplumber


class DocumentProcessor:
    """Extract text from text-based PDFs with a fallback parser."""

    def extract_text_from_pdf(self, pdf_path: str) -> str:
        text_parts = []

        try:
            reader = PdfReader(pdf_path)
            for page in reader.pages:
                text_parts.append(page.extract_text() or "")
        except Exception:
            text_parts = []

        text = "\n".join(text_parts).strip()
        if text:
            return text

        with pdfplumber.open(pdf_path) as pdf:
            return "\n".join(page.extract_text() or "" for page in pdf.pages).strip()
