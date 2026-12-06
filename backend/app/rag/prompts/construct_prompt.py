
def construct_prompt(
    query: str,
    retrieved_docs,
    conversation_history: list[dict[str, str]],
):
    MAX_DOC_CHARS = 10000

    formatted_docs = []
    remaining_chars = MAX_DOC_CHARS

    for i, doc in enumerate(retrieved_docs):
        content = doc["content"]

        if remaining_chars <= 0:
            break

        content = content[:remaining_chars]
        formatted_docs.append(
            f"Document {i + 1} ({doc['title']}):\n{content}"
        )

        remaining_chars -= len(content)

    formatted_history = "\n".join(
        f"{msg['role']}: {msg['content']}"
        for msg in conversation_history
    )

    prompt = f"""
You are a helpful assistant.

Instructions:
- Answer using retrieved documents as your primary source.
- If information is missing, say so.
- Never invent facts.
- Use conversation history for context.

Retrieved Documents:
{"\n\n".join(formatted_docs) or "No relevant documents."}

Conversation History:
{formatted_history or "No previous conversation."}

Latest User Question:
{query}

Answer clearly and accurately.
"""

    return prompt
