
from app.services.embedding_service import generate_embedding

sample_text = """
Either party may terminate this agreement
by providing 30 days written notice.
"""

embedding = generate_embedding(sample_text)

print("Embedding generated successfully!")
print("Vector dimensions:", len(embedding))
print("First 10 values:", embedding[:10])