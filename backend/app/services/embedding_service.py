import numpy as np
from app.utils.logger import logger


def normalize_embedding(embedding: np.ndarray) -> np.ndarray:
    """
    L2-normalize a single embedding vector so inner product = cosine similarity.
    """
    norm = np.linalg.norm(embedding)
    if norm == 0:
        return embedding
    return embedding / norm


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """
    Compute cosine similarity between two normalized vectors.
    """
    dot = float(np.dot(a, b))
    return max(-1.0, min(1.0, dot))
