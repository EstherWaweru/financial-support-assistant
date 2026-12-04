"""
Data ingestion pipeline which entails:
i) Retrieving data from document, websource etc
ii) Extract Text from data source
iii) Chunk the text in tokens
iv) Generate metadata
v) Generate Embeddings
vi) Store the embeddings in postgress using pgvector
"""

import requests

from app.utils.pdf_loader import load_documents, load_document
from app.utils.chunker import chunk_text
from app.core.config import get_settings
from sqlalchemy.orm import Session

from app import schemas, repositories
from app.utils.hashing import generate_content_hash

settings = get_settings()

openrouter_url = settings.openrouter_base_url + "/embeddings"


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []

    if any(not text.strip() for text in texts):
        raise ValueError("Input texts cannot contain empty strings.")

    headers = {
        "Authorization": f"Bearer {settings.openrouter_api_key}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": settings.openrouter_embedding_model,
        "input": texts,
    }

    response = requests.post(
        openrouter_url,
        headers=headers,
        json=payload,
        timeout=60,
    )

    response.raise_for_status()

    result = response.json()

    embedding_items = sorted(
        result["data"],
        key=lambda item: item["index"],
    )

    return [item["embedding"] for item in embedding_items]


def generate_embedding(text: str) -> list[float]:
    embeddings = generate_embeddings([text])
    return embeddings[0]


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
                        "content_hash": generate_content_hash(chunk),
                        "source": filename,
                        "source_type": "pdf",
                        "title": filename.rsplit(".", 1)[0],
                        "page_number": page["page_number"],
                        "chunk_index": chunk_index,
                        "metadata": {},
                    }
                )

    return all_chunks


def ingest_document(filename: str) -> list[dict]:
    document = load_document(filename)

    all_chunks = []

    for page in document["pages"]:
        chunks = chunk_text(page["text"])

        for chunk_index, chunk in enumerate(chunks):
            all_chunks.append(
                {
                    "content": chunk,
                    "content_hash": generate_content_hash(chunk),
                    "source": document["filename"],
                    "source_type": "pdf",
                    "title": filename.rsplit(".", 1)[0],
                    "page_number": page["page_number"],
                    "chunk_index": chunk_index,
                    "metadata": {},
                }
            )

    return all_chunks


def embed_documents(db: Session) -> list[dict]:
    chunks = ingest_documents()  # Load documents,extract text and chunk the data

    if not chunks:
        return []

    texts = [chunk["content"] for chunk in chunks]

    embeddings = generate_embeddings(texts)  # generate embeddings

    if len(embeddings) != len(chunks):
        raise ValueError("Number of embeddings does not match number of chunks.")
    data_chunks = []
    for chunk, embedding in zip(chunks, embeddings):
        chunk["embedding"] = embedding
        data_chunks.append(
            schemas.KnowledgeChunkCreate(
                content=chunk["content"],
                content_hash=chunk["content_hash"],
                title=chunk.get("title"),
                source=chunk["source"],
                source_type=chunk["source_type"],
                page_number=chunk.get("page_number"),
                chunk_index=chunk["chunk_index"],
                embedding=chunk["embedding"],
                metadata=chunk.get("metadata"),
            )
        )
    repositories.knowledge_chunk.create_multi(
        db=db, obj_in=data_chunks
    )  # store chunk and embeddings
    return chunks


def embed_document(filename: str) -> list[dict]:
    chunks = ingest_document(filename)

    if not chunks:
        return []

    texts = [chunk["content"] for chunk in chunks]
    embeddings = generate_embeddings(texts)

    if len(embeddings) != len(chunks):
        raise ValueError("Number of embeddings does not match number of chunks.")

    for chunk, embedding in zip(chunks, embeddings):
        chunk["embedding"] = embedding

    return chunks


def search_knowledge(db: Session, query: str) -> list[dict]:
    query_embedding = generate_embedding(query)

    results = repositories.knowledge_chunk.search_similar(
        db=db, embedding=query_embedding
    )

    return [
        {
            "content": chunk.content,
            "source": chunk.source,
            "title": chunk.title,
            "page_number": chunk.page_number,
            "distance": float(distance),
        }
        for chunk, distance in results
    ]


def ingest_and_replace_document(db: Session, source: str) -> int:
    chunks = embed_document(source)

    if not chunks:
        raise ValueError(f"No chunks found for document: {source}")

    data_chunks = repositories.knowledge_chunk.get_multi(db=db, source=source)
    if not data_chunks:
        return {"message": "No chunks of the source found"}

    repositories.knowledge_chunk.delete_multi(db=db, objs=data_chunks)

    knowledge_chunks = [
        schemas.KnowledgeChunkCreate(
            content=chunk["content"],
            content_hash=chunk["content_hash"],
            title=chunk.get("title"),
            source=chunk["source"],
            source_type=chunk["source_type"],
            page_number=chunk.get("page_number"),
            chunk_index=chunk["chunk_index"],
            embedding=chunk["embedding"],
            metadata=chunk.get("metadata"),
        )
        for chunk in chunks
    ]

    results = repositories.knowledge_chunk.create_multi(
        db=db, obj_in=knowledge_chunks
    )  # store chunk and embeddings

    return results
