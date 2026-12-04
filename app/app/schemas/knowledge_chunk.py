from pydantic import BaseModel, Json
from typing import Optional


class KnowledgeChunkCreate(BaseModel):
    content: str
    content_hash: str
    title: Optional[str] = None
    source: str
    source_type: str
    page_number: Optional[int] = 0
    chunk_index: int
    embedding: list[float]
    meta: Optional[Json] = None


class KnowledgeChunkUpdate(BaseModel):
    pass
