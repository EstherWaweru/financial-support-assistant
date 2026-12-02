from app.utils.pdf_loader import load_documents
from app.utils.chunker import chunk_text

from app import services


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


def embed_documents() -> list[dict]:
    chunks = ingest_documents()

    if not chunks:
        return []

    texts = [chunk["content"] for chunk in chunks]

    embeddings = services.generate_embeddings(texts)

    if len(embeddings) != len(chunks):
        raise ValueError("Number of embeddings does not match number of chunks.")

    for chunk, embedding in zip(chunks, embeddings):
        chunk["embedding"] = embedding

    return chunks
