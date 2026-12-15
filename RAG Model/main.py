
from rag.document_loader import load_documents
from rag.text_splitter import split_documents
from rag.embedder import embed_chunks
from rag.vector_store import VectorStore


def main():

    # STEP 1: Document Loading
    documents = load_documents("documents")

    print("\nTotal Documents:", len(documents))

    # STEP 2: Text Chunking
    chunks = split_documents(
        documents=documents,
        chunk_size=500,
        chunk_overlap=50
    )

    print("\nTotal Chunks:", len(chunks))

    # STEP 3: Embedding Generation
    embedded_chunks = embed_chunks(chunks)

    print(
        "\nTotal Embedded Chunks:",
        len(embedded_chunks)
    )

    # STEP 4: Vector Storage
    vector_store = VectorStore()

    vector_store.add_chunks(embedded_chunks)

    # Save vector store to disk
    vector_store.save(
        "storage/vector_store.npz"
    )

    # Load vector store again to verify persistence
    loaded_store = VectorStore.load(
        "storage/vector_store.npz"
    )

    print("\n========== VECTOR STORE INFO ==========")

    print(
        "Total Stored Chunks:",
        loaded_store.count()
    )

    print(
        "Embedding Shape:",
        loaded_store.embeddings.shape
    )

    print(
        "Embedding Dimensions:",
        loaded_store.embeddings.shape[1]
    )

    print("\nFirst Stored Text:")
    print(
        loaded_store.records[0]["content"]
    )


if __name__ == "__main__":
    main()
