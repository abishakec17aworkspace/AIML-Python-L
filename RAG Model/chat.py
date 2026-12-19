
from rag.vector_store import VectorStore
from rag.retriver import SemanticRetriever
from rag.context_builder import build_context
from rag.answer_generator import AnswerGenerator


def main():

    # STEP 1: Load Vector Store

    vector_store = VectorStore.load(
        "storage/vector_store.npz"
    )

    # STEP 2: Initialize Retriever

    retriever = SemanticRetriever(vector_store)

    # STEP 3: Initialize Answer Generator

    answer_generator = AnswerGenerator()

    print("\n========== PURE PYTHON RAG CHAT ==========")
    print("Ask questions about your documents.")
    print("Type 'exit' to stop.")

    while True:

        question = input("\nYou: ").strip()

        if question.lower() == "exit":
            print("Goodbye!")
            break

        if not question:
            print("Please enter a question.")
            continue

        # STEP 4: Retrieve Relevant Chunks

        retrieved_chunks = retriever.search(
            query=question,
            top_k=3
        )

        if not retrieved_chunks:
            print("\nAI: No relevant information found.")
            continue

        # STEP 5: Build Context

        context = build_context(
            retrieved_chunks=retrieved_chunks,
            max_context_chars=6000
        )

        print("\n========== RETRIEVED CONTEXT ==========")
        print(context)

        # STEP 6: Generate Answer Using Ollama

        try:

            answer = answer_generator.generate_answer(
                question=question,
                retrieved_chunks=retrieved_chunks
            )

            print("\n========== AI ANSWER ==========")
            print(answer)

        except (RuntimeError, ValueError) as error:
            print("\nError:", error)

        # STEP 7: Display Sources

        print("\n========== SOURCES ==========")

        for index, chunk in enumerate(
            retrieved_chunks,
            start=1
        ):

            print(f"\nSource {index}:")
            print("File:", chunk["source"])
            print(
                "Similarity:",
                f"{chunk['similarity']:.4f}"
            )


if __name__ == "__main__":
    main()
