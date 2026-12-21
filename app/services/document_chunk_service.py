
import re
import uuid

from sqlalchemy.orm import Session

from app.models.document_chunk import DocumentChunk
from app.services.text_chunking_service import chunk_document_text


def create_document_chunks(
    db: Session,
    document_id: str,
    extracted_text: str
):
    if not extracted_text or not extracted_text.strip():
        raise ValueError("Document extracted text is empty")

    # Split extracted text using the page markers
    parts = re.split(
        r"--- Page (\d+) ---",
        extracted_text
    )

    page_sections = []

    # Check whether page markers exist
    if len(parts) > 1:
        for index in range(1, len(parts), 2):
            page_number = int(parts[index])
            page_text = parts[index + 1].strip()

            if page_text:
                page_sections.append(
                    (page_number, page_text)
                )
    else:
        # Fallback for text without page markers
        page_sections.append((None, extracted_text))

    # Generate chunks page by page
    chunk_records = []
    global_chunk_index = 0

    for page_number, page_text in page_sections:

        chunks = chunk_document_text(page_text)

        for chunk in chunks:
            record = DocumentChunk(
                chunk_id=str(uuid.uuid4()),
                document_id=document_id,
                chunk_index=global_chunk_index,
                page_number=page_number,
                content=chunk["content"]
            )

            chunk_records.append(record)
            global_chunk_index += 1

    # Replace previous chunks for this document
    db.query(DocumentChunk).filter(
        DocumentChunk.document_id == document_id
    ).delete(synchronize_session=False)

    db.add_all(chunk_records)
    db.commit()

    return chunk_records
