from rag.vector_store import VectorStore
from rag.retriver import SemanticRetriever


def main():

    # STEP 1: Load the existing Vector Store
    vector_store = VectorStore.load(
        "storage/vector_store.npz"
    )

    # STEP 2: Initialize Semantic Retriever
    retriever = SemanticRetriever(vector_store)

    print("\n========== SEMANTIC SEARCH ==========")

    while True:

        query = input(
            "\nEnter your question (or type 'exit'): "
        )

        if query.lower().strip() == "exit":
            print("Search completed.")
            break

        # STEP 3: Search for relevant chunks
        results = retriever.search(
            query=query,
            top_k=3
        )

        # STEP 4: Display results
        print("\n========== SEARCH RESULTS ==========")

        if not results:
            print("No stored documents available.")
            continue

        for index, result in enumerate(results, start=1):

            print("\n" + "=" * 60)

            print(f"Result: {index}")

            print(
                f"Similarity: {result['similarity']:.4f}"
            )

            print(
                f"Source: {result['source']}"
            )

            print("\nContent:")

            print(result["content"])


if __name__ == "__main__":
    main()
