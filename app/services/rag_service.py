
import os
from sqlalchemy.orm import Session

from app.services.semantic_search_service import search_similar_chunks
from app.services.chat_service import generate_chat_response


MIN_SIMILARITY = float(
    os.getenv("RAG_MIN_SIMILARITY", "0.35")
)


def answer_document_question(
    db: Session,
    question: str,
    top_k: int = 5,
    document_id: str = None
):
    # 1. Retrieve relevant document chunks
    retrieved_chunks = search_similar_chunks(
        db=db,
        query=question,
        top_k=top_k,
        document_id=document_id
    )

    # 2. Filter results using similarity threshold
    relevant_chunks = [
        chunk for chunk in retrieved_chunks
        if chunk["similarity"] >= MIN_SIMILARITY
    ]

    # 3. Handle insufficient document context
    if not relevant_chunks:
        return {
            "question": question,
            "answer": (
                "I could not find sufficiently relevant "
                "information in the uploaded document "
                "to answer this question."
            ),
            "sources": [],
            "status": "insufficient_context"
        }

    # 4. Prepare context with explicit source references
    context_parts = []
    sources = []

    for index, chunk in enumerate(relevant_chunks, start=1):

        source_id = f"S{index}"

        context_parts.append(
            f"""
            [Source {source_id}]
            Document: {chunk['filename']}
            Page: {chunk['page_number']}
            Content:
            {chunk['content']}
            """
        )

        sources.append({
            "source_id": source_id,
            "filename": chunk["filename"],
            "page_number": chunk["page_number"],
            "chunk_id": chunk["chunk_id"],
            "similarity": chunk["similarity"]
        })

    context = "\n\n".join(context_parts)

    # 5. Generate a grounded answer
    answer = generate_chat_response(
        question=question,
        context=context
    )

    # 6. Return answer and source references
    return {
        "question": question,
        "answer": answer,
        "sources": sources,
        "status": "answered"
    }
