from dataclasses import dataclass, field
from uuid import uuid4
from .document_loader import Document


# 1. Define the structure of a chunk
@dataclass
class Chunk:

    id: str
    document_id: str
    content: str
    source: str

    metadata: dict = field(default_factory=dict)


# 2. Split a single document
def split_document(
    document: Document,
    chunk_size: int = 500,
    chunk_overlap: int = 50
) -> list[Chunk]:

    # Validate chunk settings
    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero")

    if chunk_overlap < 0:
        raise ValueError("Chunk overlap cannot be negative")

    if chunk_overlap >= chunk_size:
        raise ValueError(
            "Chunk overlap must be smaller than chunk size"
        )

    text = document.content

    chunks = []

    start = 0
    chunk_index = 0

    # Calculate how far to move for each new chunk
    step = chunk_size - chunk_overlap

    while start < len(text):

        end = min(start + chunk_size, len(text))

        chunk_content = text[start:end].strip()

        if chunk_content:

            chunk = Chunk(
                id=str(uuid4()),
                document_id=document.id,
                content=chunk_content,
                source=document.source,
                metadata={
                    **document.metadata,
                    "chunk_index": chunk_index,
                    "start_char": start,
                    "end_char": end
                }
            )

            chunks.append(chunk)

            chunk_index += 1

        start += step

    return chunks


# 3. Split multiple documents
def split_documents(
    documents: list[Document],
    chunk_size: int = 500,
    chunk_overlap: int = 50
) -> list[Chunk]:

    all_chunks = []

    for document in documents:

        chunks = split_document(
            document=document,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )

        all_chunks.extend(chunks)

        print(
            f"Split: {document.metadata.get('file_name', document.source)} "
            f"-> {len(chunks)} chunks"
        )

    return all_chunks
