
import numpy as np

from sentence_transformers import SentenceTransformer

from .embedder import MODEL_NAME
from .vector_store import VectorStore


class SemanticRetriever:

    def __init__(self, vector_store: VectorStore):

        self.vector_store = vector_store

        print("Loading embedding model for retrieval...")

        self.model = SentenceTransformer(MODEL_NAME)

        print("Retrieval model loaded successfully!")

    def search(
        self,
        query: str,
        top_k: int = 3
    ) -> list[dict]:

        if not query.strip():
            raise ValueError("Search query cannot be empty.")

        if top_k <= 0:
            raise ValueError("top_k must be greater than zero.")

        if not self.vector_store.records:
            return []

        # STEP 1: Convert the user's question into an embedding
        query_embedding = self.model.encode(
            query,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        query_embedding = np.asarray(
            query_embedding,
            dtype=np.float32
        )

        # STEP 2: Check embedding dimensions
        if query_embedding.shape[0] != self.vector_store.embeddings.shape[1]:
            raise ValueError(
                "Query and stored embedding dimensions do not match."
            )

        # STEP 3: Calculate similarity against all stored embeddings
        similarities = (
            self.vector_store.embeddings @ query_embedding
        )

        # STEP 4: Get the indices of the most similar chunks
        top_indices = np.argsort(similarities)[::-1][:top_k]

        # STEP 5: Return the original text and similarity scores
        results = []

        for index in top_indices:

            record = self.vector_store.records[int(index)]

            result = {
                **record,
                "similarity": float(similarities[index])
            }

            results.append(result)

        return results
