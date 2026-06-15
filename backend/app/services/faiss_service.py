import os
import pickle
import numpy as np
import faiss
from typing import Optional
from app.config import settings
from app.utils.logger import logger


class FaissService:
    """
    FAISS vector index for fast nearest-neighbor face embedding search.

    Uses IndexFlatIP (inner product = cosine similarity for normalized vectors).
    All embeddings are L2-normalized before indexing/search so that IP
    equals cosine similarity.
    """

    def __init__(self, dimension: int = settings.FAISS_DIMENSION):
        self.dimension = dimension
        self.index: Optional[faiss.Index] = None
        self.id_map: list[str] = []
        self._is_built = False

    @property
    def is_built(self) -> bool:
        return self._is_built and self.index is not None and self.index.ntotal > 0

    @property
    def size(self) -> int:
        if self.index is None:
            return 0
        return self.index.ntotal

    def build_index(self, embeddings: list[np.ndarray], face_ids: list[str]):
        """
        Build a new FAISS index from a list of face embeddings.

        Args:
            embeddings: List of L2-normalized 512-d embedding vectors.
            face_ids: Parallel list of face_id strings for each embedding.
        """
        if len(embeddings) == 0:
            logger.warning("No embeddings provided to build FAISS index")
            self.index = None
            self.id_map = []
            self._is_built = False
            return

        matrix = np.array(embeddings, dtype=np.float32)
        self._normalize(matrix)

        self.index = faiss.IndexFlatIP(self.dimension)
        self.index.add(matrix)
        self.id_map = list(face_ids)
        self._is_built = True
        logger.info(
            "FAISS index built: %d vectors, dimension %d",
            self.index.ntotal, self.dimension
        )

    def add_embeddings(self, embeddings: list[np.ndarray], face_ids: list[str]):
        """
        Add new embeddings to an existing index.

        Args:
            embeddings: List of L2-normalized 512-d embedding vectors.
            face_ids: Parallel list of face_id strings.
        """
        if len(embeddings) == 0:
            return

        matrix = np.array(embeddings, dtype=np.float32)
        self._normalize(matrix)

        if self.index is None:
            self.build_index(embeddings, face_ids)
            return

        self.index.add(matrix)
        self.id_map.extend(face_ids)
        logger.info("FAISS index updated: %d vectors total", self.index.ntotal)

    def search(self, query_embedding: np.ndarray, k: int = 50) -> list[tuple[str, float]]:
        """
        Search for the top-K nearest neighbors.

        Args:
            query_embedding: L2-normalized 512-d embedding vector.
            k: Number of nearest neighbors to return.

        Returns:
            List of (face_id, similarity_score) tuples sorted by score descending.
        """
        if not self.is_built:
            logger.warning("FAISS index not built, cannot search")
            return []

        query = query_embedding.astype(np.float32).reshape(1, -1)
        self._normalize(query)

        k_actual = min(k, self.index.ntotal)
        if k_actual <= 0:
            return []

        scores, indices = self.index.search(query, k_actual)

        results: list[tuple[str, float]] = []
        for i, idx in enumerate(indices[0]):
            if idx < 0 or idx >= len(self.id_map):
                continue
            face_id = self.id_map[idx]
            score = float(scores[0][i])
            results.append((face_id, score))

        return results

    def save(self, path: str = ""):
        """Persist the index and id_map to disk."""
        save_path = path or settings.FAISS_INDEX_PATH
        if self.index is None:
            logger.warning("No index to save")
            return

        faiss.write_index(self.index, save_path)
        map_path = save_path + ".map"
        with open(map_path, "wb") as f:
            pickle.dump(self.id_map, f)
        logger.info("FAISS index saved to %s (%d vectors)", save_path, self.index.ntotal)

    def load(self, path: str = ""):
        """Load index and id_map from disk."""
        load_path = path or settings.FAISS_INDEX_PATH
        map_path = load_path + ".map"

        if not os.path.exists(load_path):
            logger.warning("No saved FAISS index found at %s", load_path)
            return

        self.index = faiss.read_index(load_path)
        with open(map_path, "rb") as f:
            self.id_map = pickle.load(f)
        self._is_built = True
        logger.info(
            "FAISS index loaded from %s (%d vectors)",
            load_path, self.index.ntotal
        )

    def clear(self):
        """Reset the index entirely."""
        self.index = None
        self.id_map = []
        self._is_built = False

    @staticmethod
    def _normalize(vectors: np.ndarray):
        """L2-normalize a matrix of vectors in-place."""
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        norms = np.where(norms == 0, 1.0, norms)
        vectors /= norms
