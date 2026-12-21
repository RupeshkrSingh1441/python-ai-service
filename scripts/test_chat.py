
from app.services.chat_service import generate_chat_response

context = """
Page 1:
Either party may terminate this agreement
by providing 30 days written notice.

Page 2:
Termination must be communicated in writing.
"""

question = "What is the notice period for termination?"

answer = generate_chat_response(
    question=question,
    context=context
)

print("\nGenerated Answer:")
print(answer)
