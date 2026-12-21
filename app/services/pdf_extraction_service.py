
from pathlib import Path
from pypdf import PdfReader


def extract_pdf_text(file_path: str):

    pdf_path = Path(file_path)

    if not pdf_path.exists():
        raise FileNotFoundError("PDF file not found")

    reader = PdfReader(str(pdf_path), strict=False)

    page_count = len(reader.pages)

    extracted_pages = []

    for page_number, page in enumerate(reader.pages, start=1):

        page_text = page.extract_text() or ""

        # Remove NULL bytes before saving to PostgreSQL
        page_text = page_text.replace("\x00", "")

        extracted_pages.append(
            f"\n--- Page {page_number} ---\n{page_text}"
        )

    extracted_text = "\n".join(extracted_pages).strip()

    if not extracted_text:
        return {
            "extracted_text": "",
            "page_count": page_count,
            "status": "needs_ocr"
        }

    return {
        "extracted_text": extracted_text,
        "page_count": page_count,
        "status": "extracted"
    }
