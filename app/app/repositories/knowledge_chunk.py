from typing import List

from app.repositories.base import CRUDBase
from app.models.knowledge_chunk import KnowledgeChunk
from app.schemas.knowledge_chunk import KnowledgeChunkCreate, KnowledgeChunkUpdate
from fastapi.encoders import jsonable_encoder
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session


class CRUDKnowledgeChunk(
    CRUDBase[KnowledgeChunk, KnowledgeChunkCreate, KnowledgeChunkUpdate]
):
    def create_multi(
        self,
        db: Session,
        *,
        obj_in: List[KnowledgeChunkCreate],
    ) -> List[KnowledgeChunkCreate]:
        obj_list = []
        for obj in obj_in:
            obj_in_data = jsonable_encoder(obj)
            obj_list.append(obj_in_data)

        stmt = (
            insert(self.model)  # from sqlalchemy.dialects.postgresql
            .values(obj_list)
            .on_conflict_do_nothing(index_elements=["content_hash"])
            .returning(self.model)
        )
        return list(db.scalars(stmt).all())


knowledge_chunk = CRUDKnowledgeChunk(KnowledgeChunk)
