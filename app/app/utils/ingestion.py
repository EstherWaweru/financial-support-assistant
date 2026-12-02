from app.utils.pdf_loader import load_documents
from app.utils.chunker import chunk_text


def ingest_documents() -> list[dict]:
    documents = load_documents()

    all_chunks = []

    for document in documents:
        filename = document["filename"]

        for page in document["pages"]:
            chunks = chunk_text(page["text"])

            for chunk_index, chunk in enumerate(chunks):
                all_chunks.append(
                    {
                        "content": chunk,
                        "source": filename,
                        "page_number": page["page_number"],
                        "chunk_index": chunk_index,
                    }
                )

    return all_chunks
