
def build_context(
    retrieved_chunks: list[dict],
    max_context_chars: int = 6000
) -> str:

    if not retrieved_chunks:
        return ""

    if max_context_chars <= 0:
        raise ValueError(
            "Maximum context size must be greater than zero."
        )

    context_parts = []
    current_length = 0

    for index, chunk in enumerate(retrieved_chunks, start=1):

        content = chunk.get("content", "").strip()

        if not content:
            continue

        source = chunk.get("source", "Unknown source")

        chunk_text = (
            f"[Context {index}]\n"
            f"Source: {source}\n"
            f"Content:\n{content}\n"
        )

        remaining_space = max_context_chars - current_length

        if remaining_space <= 0:
            break

        if len(chunk_text) > remaining_space:
            chunk_text = chunk_text[:remaining_space]

        context_parts.append(chunk_text)
        current_length += len(chunk_text)

    return "\n".join(context_parts)
