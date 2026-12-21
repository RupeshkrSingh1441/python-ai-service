
from langchain_text_splitters import RecursiveCharacterTextSplitter


def chunk_document_text(
    text: str,
    chunk_size: int = 1000,
    chunk_overlap: int = 150
):
    if not text or not text.strip():
        return []

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    chunks = splitter.split_text(text)

    return [
        {
            "chunk_index": index,
            "content": chunk
        }
        for index, chunk in enumerate(chunks)
    ]
