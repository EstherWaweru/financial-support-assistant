from app.repositories.base import CRUDBase
from app.models.knowledge_chunk import KnowledgeChunk
from app.schemas.knowledge_chunk import KnowledgeChunkCreate, KnowledgeChunkUpdate


class CRUDKnowledgeChunk(
    CRUDBase[KnowledgeChunk, KnowledgeChunkCreate, KnowledgeChunkUpdate]
):
    pass


knowledge_chunk = CRUDKnowledgeChunk(KnowledgeChunk)
