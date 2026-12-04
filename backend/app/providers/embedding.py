from __future__ import annotations

from abc import ABC, abstractmethod

import httpx
import numpy as np

from backend.app.core.config import settings


class EmbeddingProvider(ABC):
    @abstractmethod
    async def embed(self, text: str) -> np.ndarray:
        """Return normalized float32 embedding vector."""
        pass


class OllamaEmbeddingProvider(EmbeddingProvider):
    def __init__(self, base_url: str, model: str):
        self.base_url = base_url
        self.model = model
        self.client = httpx.AsyncClient(timeout=60.0)

    async def embed(self, text: str) -> np.ndarray:
        url = f"{self.base_url}/api/embeddings"
        payload = {"model": self.model, "prompt": text}
        resp = await self.client.post(url, json=payload)
        resp.raise_for_status()
        data = resp.json()
        vec = np.array(data["embedding"], dtype=np.float32)
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        return vec

    async def close(self):
        await self.client.aclose()


class NumpyFallbackProvider(EmbeddingProvider):
    """Fallback that returns a deterministic random vector for testing."""

    def __init__(self, dim: int = 768):
        self.dim = dim

    async def embed(self, text: str) -> np.ndarray:
        rng = np.random.default_rng(hash(text) & 0xFFFFFFFF)
        vec = rng.standard_normal(self.dim).astype(np.float32)
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        return vec


def get_embedding_provider() -> EmbeddingProvider:
    """Factory: returns Ollama or fallback."""
    return OllamaEmbeddingProvider(
        base_url=settings.ollama_base_url, model=settings.ollama_embed_model
    )
