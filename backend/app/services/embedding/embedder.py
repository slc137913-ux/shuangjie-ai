"""Text embedding service using sentence-transformers."""

from functools import lru_cache
from typing import Optional

from app.config import settings


class Embedder:
    """Generates text embeddings for semantic search.

    Uses sentence-transformers with a Chinese-optimized model.
    Lazy-loads the model on first use.
    """

    def __init__(self):
        self._model = None
        self.model_name = settings.embedding_model

    def _load_model(self):
        """Load the embedding model (lazy, on first use)."""
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            print(f"[Embedder] Loading model: {self.model_name}")
            self._model = SentenceTransformer(
                self.model_name,
                device=settings.embedding_device,
            )

    def encode(self, texts: list[str]) -> list[list[float]]:
        """Encode a list of texts into embedding vectors."""
        self._load_model()
        embeddings = self._model.encode(texts, normalize_embeddings=True)
        return embeddings.tolist()

    def encode_one(self, text: str) -> list[float]:
        """Encode a single text string."""
        return self.encode([text])[0]


# Global singleton
_embedder: Optional[Embedder] = None


def get_embedder() -> Embedder:
    """Get or create the global embedder instance."""
    global _embedder
    if _embedder is None:
        _embedder = Embedder()
    return _embedder
