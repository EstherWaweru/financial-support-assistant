
from pathlib import Path

from pypdf import PdfReader


BASE_DIR = Path(__file__).resolve().parent.parent

PDF_FILE = (
    BASE_DIR
    / "app"
    / "knowledge_base"
    / "documents"
    / "transfer_faqs.pdf"
)


def extract_text(pdf_path: Path) -> str:
    reader = PdfReader(pdf_path)

    extracted_pages = []

    for page in reader.pages:
        text = page.extract_text()

        if text:
            extracted_pages.append(text)

    return "\n".join(extracted_pages)


if __name__ == "__main__":
    extracted_text = extract_text(PDF_FILE)

    print(extracted_text)
