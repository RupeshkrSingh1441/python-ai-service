
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
api_key = os.getenv("AZURE_OPENAI_API_KEY")
deployment = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT")

if not endpoint or not api_key or not deployment:
    raise ValueError(
        "Azure OpenAI embedding configuration is missing"
    )

client = OpenAI(
    base_url=f"{endpoint.rstrip('/')}/openai/v1/",
    api_key=api_key
)


def generate_embedding(text: str):
    if not text or not text.strip():
        raise ValueError("Text cannot be empty")

    response = client.embeddings.create(
        model=deployment,
        input=text
    )

    return response.data[0].embedding
