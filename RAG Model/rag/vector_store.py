
import json
from pathlib import Path

import numpy as np

from .embedder import EmbeddedChunk


class VectorStore:

    def __init__(self):

        self.embeddings = np.empty(
            (0, 0),
            dtype=np.float32
        )

        self.records = []

    # Add embeddings and their related information
    def add_chunks(
        self,
        embedded_chunks: list[EmbeddedChunk]
    ):

        if not embedded_chunks:
            print("No embeddings to store.")
            return

        new_embeddings = np.asarray(
            [
                chunk.embedding
                for chunk in embedded_chunks
            ],
            dtype=np.float32
        )

        # Check embedding dimensions
        if self.embeddings.size == 0:
            self.embeddings = new_embeddings

        else:

            if self.embeddings.shape[1] != new_embeddings.shape[1]:
                raise ValueError(
                    "Embedding dimensions do not match."
                )

            self.embeddings = np.vstack(
                [self.embeddings, new_embeddings]
            )

        # Store original text and metadata
        for chunk in embedded_chunks:

            record = {
                "chunk_id": chunk.chunk_id,
                "document_id": chunk.document_id,
                "content": chunk.content,
                "source": chunk.source,
                "metadata": chunk.metadata
            }

            self.records.append(record)

        print(
            f"Added {len(embedded_chunks)} chunks to vector store."
        )

    # Save vectors and records to disk
    def save(self, file_path: str):

        if not self.records:
            raise ValueError(
                "Cannot save an empty vector store."
            )

        path = Path(file_path)

        path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        np.savez_compressed(
            path,
            embeddings=self.embeddings,
            records=np.array(
                json.dumps(self.records)
            )
        )

        print(f"Vector store saved: {path.resolve()}")

    # Load vectors and records from disk
    @classmethod
    def load(cls, file_path: str):

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(
                f"Vector store not found: {file_path}"
            )

        store = cls()

        with np.load(
            path,
            allow_pickle=False
        ) as data:

            store.embeddings = data[
                "embeddings"
            ].astype(np.float32)

            store.records = json.loads(
                data["records"].item()
            )

        if len(store.records) != len(store.embeddings):
            raise ValueError(
                "Stored records and embeddings do not match."
            )

        print(
            f"Loaded {len(store.records)} chunks from vector store."
        )

        return store

    # Return number of stored chunks
    def count(self):

        return len(self.records)
