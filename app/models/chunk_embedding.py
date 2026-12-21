
import uuid

from sqlalchemy import (
    Column,
    String,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    func
)
from pgvector.sqlalchemy import Vector

from app.core.database import Base


class ChunkEmbedding(Base):
    __tablename__ = "chunk_embeddings"

    __table_args__ = (
        UniqueConstraint(
            "chunk_id",
            name="uq_chunk_embeddings_chunk_id"
        ),
    )

    embedding_id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    chunk_id = Column(
        String(36),
        ForeignKey(
            "document_chunks.chunk_id",
            ondelete="CASCADE"
        ),
        nullable=False
    )

    embedding = Column(
        Vector(1536),
        nullable=False
    )

    model_name = Column(
        String(100),
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
