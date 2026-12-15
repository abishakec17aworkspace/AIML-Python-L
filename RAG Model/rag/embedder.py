
from dataclasses import dataclass, field

from sentence_transformers import SentenceTransformer

from .text_splitter import Chunk


# 1. Embedding model configuration
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


# 2. Define the structure of an embedded chunk
@dataclass
class EmbeddedChunk:

    chunk_id: str
    document_id: str
    content: str
    source: str

    embedding: list[float]

    metadata: dict = field(default_factory=dict)


# 3. Generate embeddings for multiple chunks
def embed_chunks(
    chunks: list[Chunk]
) -> list[EmbeddedChunk]:

    if not chunks:
        return []

    # Load the embedding model
    print("\nLoading embedding model...")

    model = SentenceTransformer(MODEL_NAME)

    print("Embedding model loaded successfully!")

    # Extract text from chunks
    texts = [
        chunk.content
        for chunk in chunks
    ]

    # Convert text into numerical vectors
    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    # Combine embeddings with their original chunk information
    embedded_chunks = []

    for chunk, embedding in zip(chunks, embeddings):

        embedded_chunk = EmbeddedChunk(
            chunk_id=chunk.id,
            document_id=chunk.document_id,
            content=chunk.content,
            source=chunk.source,
            embedding=embedding.tolist(),
            metadata=chunk.metadata.copy()
        )

        embedded_chunks.append(embedded_chunk)

    print(
        f"\nGenerated embeddings for {len(embedded_chunks)} chunks."
    )

    return embedded_chunks
