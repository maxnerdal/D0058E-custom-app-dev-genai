"""
RAG-based conversation memory module.

This module implements conversation memory using a vector store (ChromaDB).
Instead of keeping all messages in a fixed-size array, each message is
embedded and stored in a vector database. Relevant past messages are
retrieved by semantic similarity for each new query.

Students can experiment with:
- top_k: how many past messages to retrieve
- min_score: minimum similarity threshold for retrieval
- Embedding model choice (affects what "similar" means)

Architecture:
    add_message(role, content)
        → embed content
        → store in ChromaDB with metadata

    retrieve_context(query, top_k, min_score)
        → embed query
        → search ChromaDB for similar past messages
        → filter by min_score
        → return top-K relevant messages as context
"""

import os
from pathlib import Path

# Ensure rag-app AI modules are importable
_app_root = Path(__file__).resolve().parent.parent
import sys
if str(_app_root) not in sys.path:
    sys.path.insert(0, str(_app_root))


class RAGMemory:
    """
    Vector store-based conversation memory.

    Stores each message as an embedding in ChromaDB and retrieves
    relevant past messages by semantic similarity.

    Unlike fixed-window memory:
    - Can recall facts from ANY point in history (not just recent)
    - Scales to unlimited conversation length
    - Retrieves only relevant context (saves token budget)

    Trade-offs vs. fixed-window:
    - Adds embedding + search latency per message (~50ms)
    - Retrieval is by relevance, not recency (may miss "continue" type queries)
    - Requires sentence-transformers + chromadb dependencies
    """

    def __init__(self, persist_dir: str = None, collection_name: str = "rag_memory"):
        """
        Initialize RAG memory.

        Args:
            persist_dir: Directory for ChromaDB storage.
                         Defaults to rag-app/data/rag_memory_db/
            collection_name: ChromaDB collection name for this conversation.
        """
        from ai.vectorstore import VectorStore

        if persist_dir is None:
            persist_dir = str(_app_root / "data" / "rag_memory_db")

        self._store = VectorStore(persist_directory=persist_dir)
        self._collection_name = collection_name
        self._msg_count = 0

    def add_message(self, role: str, content: str) -> int:
        """
        Embed and store a message in the vector database.

        Each message gets an embedding vector (via sentence-transformers)
        and is stored with metadata (role, index).

        Args:
            role: "user" or "assistant"
            content: Message text

        Returns:
            The message index (sequential counter).
        """
        from ai.embeddings import embed_text

        self._msg_count += 1
        embedding = embed_text(content).tolist()

        self._store.add_documents(
            texts=[content],
            embeddings=[embedding],
            metadatas=[{"role": role, "index": self._msg_count}],
            collection_name=self._collection_name,
        )

        return self._msg_count

    def retrieve_context(self, query: str, top_k: int = 3, min_score: float = 0.0) -> list:
        """
        Retrieve relevant past messages for a query.

        Embeds the query, searches ChromaDB for similar stored messages,
        and returns those above the minimum score threshold.

        Args:
            query: The new message to find context for.
            top_k: Maximum number of past messages to retrieve.
            min_score: Minimum cosine similarity score (0.0-1.0).
                       Messages below this threshold are excluded.

        Returns:
            List of dicts: [{"text": str, "score": float, "role": str, "index": int}]
            Sorted by original conversation order (index), not by score.
        """
        from ai.embeddings import embed_text

        if self._msg_count == 0:
            return []

        query_embedding = embed_text(query).tolist()

        try:
            results = self._store.query(
                query_embedding=query_embedding,
                top_k=min(top_k, self._msg_count),
                collection_name=self._collection_name,
            )
        except Exception:
            return []

        docs = results.get("documents", [])
        dists = results.get("distances", [])
        metas = results.get("metadatas", [])

        # Convert distances to scores and filter by min_score
        retrieved = []
        for doc, dist, meta in zip(docs, dists, metas):
            score = max(0.0, min(1.0, 1.0 - (dist / 2.0)))
            if score >= min_score:
                retrieved.append({
                    "text": doc,
                    "score": round(score, 3),
                    "role": meta.get("role", "unknown") if meta else "unknown",
                    "index": meta.get("index", 0) if meta else 0,
                })

        # Sort by original conversation order
        retrieved.sort(key=lambda x: x["index"])
        return retrieved

    def get_all_messages(self) -> list:
        """
        Get all messages currently stored in the vector database.

        Returns:
            List of dicts: [{"text": str, "role": str, "index": int}]
            Sorted by index.
        """
        try:
            collection = self._store.client.get_or_create_collection(
                name=self._collection_name
            )
            all_data = collection.get(include=["documents", "metadatas"])
            docs = all_data.get("documents", [])
            metas = all_data.get("metadatas", [])

            messages = []
            for doc, meta in zip(docs, metas):
                messages.append({
                    "text": doc[:100] + ("..." if len(doc) > 100 else ""),
                    "role": meta.get("role", "unknown") if meta else "unknown",
                    "index": meta.get("index", 0) if meta else 0,
                })
            messages.sort(key=lambda x: x["index"])
            return messages
        except Exception:
            return []

    def get_message_count(self) -> int:
        """Return the total number of messages stored."""
        return self._msg_count

    def clear(self) -> None:
        """Clear all stored messages."""
        self._store.delete_collection(self._collection_name)
        self._msg_count = 0


# TODO (Lab 2, Task 2.1): Students can extend this class with:
# - Summarization of old messages before storing
# - Hybrid retrieval (recent N + RAG for older)
# - Multi-collection support (per-topic memory)
# - Decay factor (reduce score for very old messages)
