import asyncio
import numpy as np
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import async_session
from app.services.faiss_service import FaissService
from app.repositories.face_repository import FaceRepository, bytes_to_embed
from app.utils.logger import logger


class IndexService:
    """
    Manages FAISS index building and rebuilding from the database.
    Runs as a background task so the API stays responsive.
    """

    def __init__(self, faiss_service: FaissService):
        self.faiss = faiss_service
        self._rebuild_lock = asyncio.Lock()
        self._rebuild_in_progress = False

    @property
    def is_rebuilding(self) -> bool:
        return self._rebuild_in_progress

    async def rebuild_index(self):
        """
        Rebuild the entire FAISS index from all faces in the database.
        Runs inside a lock to prevent concurrent rebuilds.
        """
        if self._rebuild_in_progress:
            logger.warning("Index rebuild already in progress, skipping")
            return

        async with self._rebuild_lock:
            self._rebuild_in_progress = True
            try:
                logger.info("Starting full index rebuild...")
                async with async_session() as db:
                    face_repo = FaceRepository(db)
                    faces = await face_repo.get_all_faces()

                if not faces:
                    self.faiss.clear()
                    logger.info("No faces found, index cleared")
                    return

                embeddings: list[np.ndarray] = []
                face_ids: list[str] = []

                for face in faces:
                    emb = bytes_to_embed(face.embedding_vector)
                    norm = np.linalg.norm(emb)
                    if norm > 0:
                        emb = emb / norm
                    embeddings.append(emb)
                    face_ids.append(face.face_id)

                self.faiss.build_index(embeddings, face_ids)
                self.faiss.save()
                logger.info(
                    "Index rebuild complete: %d vectors indexed",
                    len(embeddings)
                )
            except Exception as e:
                logger.error("Index rebuild failed: %s", str(e))
                raise
            finally:
                self._rebuild_in_progress = False

    async def incremental_update(self, new_embeddings: list[np.ndarray], new_face_ids: list[str]):
        """
        Add new embeddings to the existing index without full rebuild.

        Args:
            new_embeddings: List of L2-normalized embedding vectors.
            new_face_ids: Parallel list of face_id strings.
        """
        if not new_embeddings:
            return

        normalized = []
        for emb in new_embeddings:
            norm = np.linalg.norm(emb)
            if norm > 0:
                normalized.append(emb / norm)
            else:
                normalized.append(emb)

        self.faiss.add_embeddings(normalized, new_face_ids)
        self.faiss.save()
        logger.info("Incremental index update: %d vectors added", len(new_embeddings))

    async def load_or_rebuild(self):
        """
        Load FAISS index from disk on startup; if not found, rebuild from DB.
        """
        self.faiss.load()
        if not self.faiss.is_built:
            logger.info("No saved index found, rebuilding from database...")
            await self.rebuild_index()
