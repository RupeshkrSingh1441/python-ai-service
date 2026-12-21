
from sqlalchemy.orm import Session

from app.models.document_chunk import DocumentChunk
from app.models.chunk_embedding import ChunkEmbedding
from app.services.embedding_service import generate_embedding


def generate_document_embeddings(
    db: Session,
    document_id: str
):
    chunks = (
        db.query(DocumentChunk)
        .filter(DocumentChunk.document_id == document_id)
        .order_by(DocumentChunk.chunk_index)
        .all()
    )

    if not chunks:
        raise ValueError("No document chunks found")

    processed_count = 0

    try:
        for chunk in chunks:

            existing_embedding = (
                db.query(ChunkEmbedding)
                .filter(
                    ChunkEmbedding.chunk_id == chunk.chunk_id
                )
                .first()
            )

            # Skip chunks that already have embeddings
            if existing_embedding:
                continue

            vector = generate_embedding(chunk.content)

            if len(vector) != 1536:
                raise ValueError(
                    "Unexpected embedding dimensions"
                )

            embedding_record = ChunkEmbedding(
                chunk_id=chunk.chunk_id,
                embedding=vector,
                model_name="text-embedding-3-small"
            )

            db.add(embedding_record)
            processed_count += 1

        db.commit()

        return {
            "document_id": document_id,
            "total_chunks": len(chunks),
            "new_embeddings": processed_count,
            "skipped_embeddings": len(chunks) - processed_count
        }

    except Exception:
        db.rollback()
        raise
