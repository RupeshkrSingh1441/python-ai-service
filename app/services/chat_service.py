
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
api_key = os.getenv("AZURE_OPENAI_API_KEY")
deployment = os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT")

if not endpoint or not api_key or not deployment:
    raise ValueError(
        "Azure OpenAI chat configuration is missing"
    )

client = OpenAI(
    base_url=f"{endpoint.rstrip('/')}/openai/v1/",
    api_key=api_key
)



def generate_chat_response(
    question: str,
    context: str,
    instructions: str = None
) -> str:

    if not question or not question.strip():
        raise ValueError("Question cannot be empty")

    if not context or not context.strip():
        raise ValueError("Document context cannot be empty")

    default_instructions = (
        "You are an enterprise legal document assistant. "
        "Answer using only the supplied document context. "
        "Never invent facts or legal clauses. "
        "Cite factual claims using the provided source IDs "
        "and page numbers when available. "
        "If the context does not contain enough information, "
        "clearly state that. "
        "You provide information for human review, "
        "not final legal advice."
    )

    response = client.responses.create(
        model=deployment,
        instructions=instructions or default_instructions,
        input=f"""
        Document context:
        {context}

        User question:
        {question}
        """
    )

    return response.output_text
