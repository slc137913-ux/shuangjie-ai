"""ChromaDB vector store for policy and product embeddings."""

from typing import Optional

import chromadb
from chromadb.config import Settings as ChromaSettings

from app.config import settings


class VectorStore:
    """Manages ChromaDB collections for policy and product embeddings."""

    POLICY_COLLECTION = "policy_embeddings"
    PRODUCT_COLLECTION = "product_embeddings"

    def __init__(self):
        self._client: Optional[chromadb.Client] = None
        self._policy_collection = None
        self._product_collection = None

    def _get_client(self) -> chromadb.Client:
        if self._client is None:
            self._client = chromadb.PersistentClient(
                path=settings.chroma_persist_dir,
                settings=ChromaSettings(anonymized_telemetry=False),
            )
        return self._client

    def _get_policy_collection(self):
        if self._policy_collection is None:
            client = self._get_client()
            self._policy_collection = client.get_or_create_collection(
                name=self.POLICY_COLLECTION,
                metadata={"hnsw:space": "cosine"},
            )
        return self._policy_collection

    def _get_product_collection(self):
        if self._product_collection is None:
            client = self._get_client()
            self._product_collection = client.get_or_create_collection(
                name=self.PRODUCT_COLLECTION,
                metadata={"hnsw:space": "cosine"},
            )
        return self._product_collection

    # --- Policy embeddings ---

    def add_policy_embeddings(
        self,
        policy_id: int,
        chunks: list[str],
        embeddings: list[list[float]],
    ):
        """Store policy text chunks with embeddings."""
        collection = self._get_policy_collection()
        ids = [f"policy_{policy_id}_chunk_{i}" for i in range(len(chunks))]
        metadatas = [
            {"policy_id": policy_id, "chunk_index": i}
            for i in range(len(chunks))
        ]
        collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=chunks,
            metadatas=metadatas,
        )

    def search_policies(self, query_embedding: list[float], top_k: int = 10):
        """Search policies by query embedding."""
        collection = self._get_policy_collection()
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
        )
        return results

    def delete_policy_embeddings(self, policy_id: int):
        """Remove all embeddings for a given policy."""
        collection = self._get_policy_collection()
        collection.delete(where={"policy_id": policy_id})

    # --- Product embeddings ---

    def add_product_embedding(
        self,
        product_id: int,
        text: str,
        embedding: list[float],
        metadata: Optional[dict] = None,
    ):
        """Store a product embedding."""
        collection = self._get_product_collection()
        _metadata = metadata or {}
        _metadata.update({"product_id": product_id})
        collection.add(
            ids=[f"product_{product_id}"],
            embeddings=[embedding],
            documents=[text],
            metadatas=[_metadata],
        )

    def update_product_embedding(
        self,
        product_id: int,
        text: str,
        embedding: list[float],
        metadata: Optional[dict] = None,
    ):
        """Update or replace a product embedding."""
        self.delete_product_embeddings(product_id)
        self.add_product_embedding(product_id, text, embedding, metadata)

    def search_products(self, query_embedding: list[float], top_k: int = 20):
        """Search products by query embedding."""
        collection = self._get_product_collection()
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
        )
        return results

    def delete_product_embeddings(self, product_id: int):
        """Remove all embeddings for a given product."""
        collection = self._get_product_collection()
        collection.delete(where={"product_id": product_id})


# Global singleton
_vector_store: Optional[VectorStore] = None


def get_vector_store() -> VectorStore:
    """Get or create the global VectorStore instance."""
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStore()
        print(f"[VectorStore] Initialized at {settings.chroma_persist_dir}")
    return _vector_store
