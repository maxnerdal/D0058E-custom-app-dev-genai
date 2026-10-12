"""
Prompt templates for RAG Memory Chat.

This module defines how retrieved context is injected into the LLM prompt.
Students can experiment with different prompt structures to see how
context presentation affects response quality.

Key design decisions:
- How to format retrieved memories (numbered, with scores, with roles)
- What instructions to give the LLM about using the context
- Whether to include the retrieval scores in the prompt
"""

# System prompt for RAG memory chat
RAG_MEMORY_SYSTEM_PROMPT = (
    "You are a helpful assistant with access to conversation memory. "
    "Relevant past messages from this conversation are provided as retrieved memories. "
    "Use them to maintain context and recall previously mentioned facts. "
    "If the memories contain relevant information, incorporate it naturally into your response. "
    "If the memories are not relevant to the current question, you may ignore them."
)

# TODO: Students can add alternative system prompts:
# - A stricter version that ONLY uses memory (no general knowledge)
# - A version that always cites which memory it used
# - A version optimized for factual recall vs. conversational flow


def build_rag_memory_prompt(user_message: str, retrieved_context: list) -> str:
    """
    Build the prompt with retrieved memory context.

    Formats the retrieved past messages and combines them with the user's
    current message into a single prompt string for the LLM.

    Args:
        user_message: The user's current message.
        retrieved_context: List of retrieved memory dicts from RAGMemory.retrieve_context():
                          [{"text": str, "score": float, "role": str, "index": int}]

    Returns:
        Formatted prompt string containing memories + user message.
    """
    if not retrieved_context:
        # No context available — just the user message
        return f"User: {user_message}\n\nAssistant:"

    # Format retrieved memories
    memory_parts = []
    for i, mem in enumerate(retrieved_context, 1):
        memory_parts.append(
            f"[Memory {i}, {mem['role']}, score={mem['score']}]: {mem['text']}"
        )

    memories_text = "\n".join(memory_parts)

    # Combine into full prompt
    prompt = (
        f"Retrieved conversation memories:\n"
        f"{memories_text}\n\n"
        f"User: {user_message}\n\n"
        f"Assistant:"
    )

    return prompt


# TODO (Lab 2): Students can implement alternative prompt templates:
#
# def build_rag_memory_prompt_concise(user_message, retrieved_context):
#     """Only include memory text, no scores or roles."""
#     ...
#
# def build_rag_memory_prompt_structured(user_message, retrieved_context):
#     """Use numbered list with explicit instructions."""
#     ...
#
# def build_rag_memory_prompt_chain_of_thought(user_message, retrieved_context):
#     """Ask the LLM to reason about which memories are relevant."""
#     ...
