
from sqlalchemy.orm import Session

from app.models.chunk_embedding import ChunkEmbedding
from app.models.document_chunk import DocumentChunk
from app.models.document import Document
from app.services.embedding_service import generate_embedding


def search_similar_chunks(
    db: Session,
    query: str,
    top_k: int = 5,
    document_id: str = None
):
    if not query or not query.strip():
        raise ValueError("Search query cannot be empty")

    if top_k < 1 or top_k > 20:
        raise ValueError("top_k must be between 1 and 20")

    # Generate embedding for the user's question
    query_embedding = generate_embedding(query)

    # Calculate cosine distance using pgvector
    distance = ChunkEmbedding.embedding.cosine_distance(
        query_embedding
    ).label("distance")

    search_query = (
        db.query(
            DocumentChunk.chunk_id,
            DocumentChunk.document_id,
            DocumentChunk.chunk_index,
            DocumentChunk.page_number,
            DocumentChunk.content,
            Document.filename,
            distance
        )
        .join(
            ChunkEmbedding,
            ChunkEmbedding.chunk_id == DocumentChunk.chunk_id
        )
        .join(
            Document,
            Document.document_id == DocumentChunk.document_id
        )
    )

    # Optional: restrict search to one document
    if document_id:
        search_query = search_query.filter(
            DocumentChunk.document_id == document_id
        )

    results = (
        search_query
        .order_by(distance)
        .limit(top_k)
        .all()
    )

    return [
        {
            "chunk_id": result.chunk_id,
            "document_id": result.document_id,
            "filename": result.filename,
            "chunk_index": result.chunk_index,
            "page_number": result.page_number,
            "content": result.content,
            "similarity": round(1 - float(result.distance), 4)
        }
        for result in results
    ]
