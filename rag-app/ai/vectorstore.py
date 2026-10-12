"""
Vector store module for the RAG pipeline.

Provides a ChromaDB-based vector store for storing and
querying document embeddings. ChromaDB handles persistence
and similarity search efficiently.

In this task you will implement:
- Connecting to ChromaDB with persistent storage
- Adding documents with embeddings and metadata
- Querying for similar documents using cosine similarity
- Managing collections (delete, list)
"""

import uuid
from typing import Optional

try:
    import chromadb
except ImportError:
    chromadb = None


class VectorStore:
    """ChromaDB-based vector store for document embeddings.

    ChromaDB is a vector database that stores embeddings and enables
    fast similarity search. It uses HNSW (Hierarchical Navigable Small
    World) graphs internally for approximate nearest neighbor search.

    Key concepts:
    - Collection: a named group of documents (like a database table)
    - Embedding: a vector (list of floats) representing a text chunk
    - Cosine similarity: measures how similar two vectors are (0-2 distance scale)
    - Persistence: data is saved to disk so it survives app restarts
    """

    def __init__(self, persist_directory: str = "./data/chromadb"):
        """
        Initialize the vector store.
        """
        
        ###
        ### Max implementation
        
        if chromadb is None:
            raise ImportError("chromadb is not installed. Run: pip install chromadb")

        self.persist_directory = persist_directory
        self.client = chromadb.PersistentClient(path=persist_directory)
        ###

    def add_documents(
        self,
        texts: list,
        embeddings: list,
        metadatas: list,
        collection_name: str = "default",
    ) -> None:
        """
        Add documents with their embeddings to the store.

        Args:
            texts: Document text chunks.
            embeddings: Corresponding embedding vectors (list of lists of floats).
            metadatas: Metadata for each chunk (e.g., {"chunk_index": 0, "source": "file.pdf"}).
            collection_name: Target collection name.
        """
        ###
        ### Max implementation
        if not texts:
            return
        
        collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},
        )

        ids = [str(uuid.uuid4()) for _ in texts]

        clean_metadatas = []
        
        for meta in metadatas:
            clean = {}
            for key, value in meta.items():
                if isinstance(value, (str, int, float, bool)):
                    clean[key] = value
                else:
                    clean[key] = str(value)
            clean_metadatas.append(clean)

        collection.add(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=clean_metadatas,
        )
        ###

    def query(
        self,
        query_embedding: list,
        top_k: int = 5,
        collection_name: str = "default",
    ) -> dict:
        
        """
        Query the vector store for similar documents.

        Note: ChromaDB returns cosine DISTANCES (not similarities):
        - Distance 0.0 = identical vectors
        - Distance 2.0 = opposite vectors
        - To convert to similarity: similarity = 1.0 - (distance / 2.0)

        Args:
            query_embedding: The query vector (list of floats).
            top_k: Number of results to return.
            collection_name: Collection to search.

        Returns:
            {"documents": list[str], "distances": list[float], "metadatas": list[dict]}
        """
        ###
        ### Max implementation
        empty = {"documents": [], "distances": [], "metadatas": []}

        try:
            collection = self.client.get_collection(name=collection_name)
        except Exception:
            return empty

        count = collection.count()
        if count == 0:
            return empty

        top_k = min(top_k, count)

        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
        )

        return {
            "documents": results["documents"][0],
            "distances": results["distances"][0],
            "metadatas": results["metadatas"][0],
        }
        ###
    
    def delete_collection(self, collection_name: str = "default") -> None:
        """
        Delete a collection and all its documents.

        TODO: Implement this method:
        1. Try to delete the collection using self.client.delete_collection(name=...)
        2. Catch any exception (collection may not exist — that's fine)

        Args:
            collection_name: Name of collection to delete.
        """
        ###
        ### Max implementation
        try:
            self.client.delete_collection(name=collection_name)
        except Exception:
            pass

    def list_collections(self) -> list:
        """
        List all collection names.

        Returns:
            List of collection name strings.
        """
        ### Max implementation
        ###
        return [collection.name for collection in self.client.list_collections()]
        ###
