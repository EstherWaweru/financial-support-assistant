from pathlib import Path

from pypdf import PdfReader

DOCUMENTS_DIR = Path(__file__).parent.parent / "knowledge_base/documents"


def extract_pdf_text(pdf_path: Path) -> dict:
    reader = PdfReader(pdf_path)

    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        if text.strip():
            pages.append(
                {
                    "page_number": page_number,
                    "text": text.strip(),
                }
            )

    return {
        "filename": pdf_path.name,
        "pages": pages,
    }


def load_documents() -> list[dict]:
    documents = []

    for pdf_path in DOCUMENTS_DIR.glob("*.pdf"):
        document = extract_pdf_text(pdf_path)
        documents.append(document)

    return documents


def load_document(filename: str) -> dict:
    pdf_path = DOCUMENTS_DIR / filename

    if not pdf_path.exists():
        raise FileNotFoundError(f"Document not found: {filename}")

    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF documents are supported.")

    return extract_pdf_text(pdf_path)
