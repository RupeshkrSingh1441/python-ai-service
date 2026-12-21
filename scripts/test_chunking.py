
from app.services.text_chunking_service import chunk_document_text

sample_text = """
This is a legal agreement between Party A and Party B.

Payment Terms:
Party B must pay the agreed amount within 30 days.

Termination:
Either party can terminate this agreement by providing
30 days written notice.

Confidentiality:
Both parties must protect confidential information.
"""

chunks = chunk_document_text(
    sample_text,
    chunk_size=150,
    chunk_overlap=30
)

print(f"\nTotal chunks generated: {len(chunks)}")

for chunk in chunks:
    print("\n" + "=" * 50)
    print(f"Chunk Index: {chunk['chunk_index']}")
    print(f"Content Length: {len(chunk['content'])}")
    print(chunk["content"])
