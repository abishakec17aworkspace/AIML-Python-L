
import requests

from rag.context_builder import build_context


class AnswerGenerator:

    def __init__(
        self,
        model: str = "qwen2.5:0.5b",
        base_url: str = "http://localhost:11434/api/generate"
    ):

        self.model = model
        self.base_url = base_url

    # --------------------------------------------------
    # NORMALIZE RETRIEVED CHUNKS
    # --------------------------------------------------

    def filter_relevant_chunks(
        self,
        retrieved_chunks: list[dict],
        similarity_threshold: float = 0.30
    ) -> list[dict]:

        relevant_chunks = []

        for item in retrieved_chunks:

            # Support both nested and flat retrieval results
            record = item.get("record", item)

            if not isinstance(record, dict):
                continue

            similarity = item.get(
                "similarity",
                record.get("similarity")
            )

            # Ignore unrelated chunks with low similarity
            if (
                similarity is not None
                and similarity < similarity_threshold
            ):
                continue

            chunk = record.copy()

            if similarity is not None:
                chunk["similarity"] = similarity

            relevant_chunks.append(chunk)

        return relevant_chunks

    # --------------------------------------------------
    # GENERATE ANSWER
    # --------------------------------------------------

    def generate_answer(
        self,
        question: str,
        retrieved_chunks: list[dict]
    ) -> str:

        # STEP 1: Filter irrelevant chunks
        relevant_chunks = self.filter_relevant_chunks(
            retrieved_chunks
        )

        if not relevant_chunks:
            return (
                "I couldn't find enough relevant information "
                "in your documents to answer this question."
            )

        # STEP 2: Build context
        context = build_context(
            relevant_chunks,
            max_context_chars=6000
        )

        if not context.strip():
            return (
                "I couldn't find enough relevant information "
                "in your documents to answer this question."
            )

        # STEP 3: Create structured prompt
        prompt = f"""
You are a helpful AI assistant answering questions
using the provided document context.

DOCUMENT CONTEXT:
{context}

USER QUESTION:
{question}

INSTRUCTIONS:
ANSWER QUALITY RULES:

1. Answer the exact question asked.
2. Never repeat the same information.
3. Do not add unrelated topics.
4. Use headings when the answer has multiple sections.
5. Use numbered points for steps and processes.
6. Use bullet points for explanations.
7. Explain technical terms in simple language.
8. Provide practical examples when supported by context.
9. Only provide code when the user requests code
   or when code is necessary to answer the question.
10. Never invent Python libraries, functions,
    implementations, or code examples.
11. When providing code, ensure it is logically
    correct and explain what it does.
12. If the user says "yes, further", "continue",
    or "explain more", use the previous conversation
    to understand what they want expanded.
13. Avoid repeating the entire previous answer
    when only one part needs further explanation.
14. If the retrieved context is insufficient,
    clearly say so.
    
EXPECTED ANSWER STYLE:

## Main Topic

Brief introductory explanation.

## Main Points

- First important point.
  - Short explanation.
- Second important point.
  - Short explanation.

## Examples

- Example 1
- Example 2

IMPORTANT:
Return the answer directly in Markdown.
Do not explain these instructions.
Do not include unrelated information.

ANSWER:
"""

        # STEP 4: Send prompt to Ollama
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.1,
                "num_predict": 450
            }
        }

        try:

            response = requests.post(
                self.base_url,
                json=payload,
                timeout=180
            )

            response.raise_for_status()

            result = response.json()

            return result.get(
                "response",
                "The model did not return an answer."
            ).strip()

        except requests.exceptions.RequestException as error:

            raise RuntimeError(
                f"Unable to communicate with Ollama: {error}"
            ) from error
