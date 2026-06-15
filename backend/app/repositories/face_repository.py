import pickle
import numpy as np
from sqlalchemy import select, delete, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.face_model import Face
from app.utils.logger import logger


def embed_to_bytes(embedding: np.ndarray) -> bytes:
    return pickle.dumps(embedding)


def bytes_to_embed(data: bytes) -> np.ndarray:
    return pickle.loads(data)


class FaceRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self,
        face_id: str,
        photo_id: str,
        embedding: np.ndarray,
        bbox: list[float],
        confidence: float,
    ) -> Face:
        face = Face(
            face_id=face_id,
            photo_id=photo_id,
            embedding_vector=embed_to_bytes(embedding),
            bbox_x1=float(bbox[0]),
            bbox_y1=float(bbox[1]),
            bbox_x2=float(bbox[2]),
            bbox_y2=float(bbox[3]),
            confidence=float(confidence),
        )
        self.db.add(face)
        await self.db.commit()
        await self.db.refresh(face)
        return face

    async def get_by_face_id(self, face_id: str) -> Face | None:
        result = await self.db.execute(
            select(Face).where(Face.face_id == face_id)
        )
        return result.scalar_one_or_none()

    async def get_by_photo_id(self, photo_id: str) -> list[Face]:
        result = await self.db.execute(
            select(Face).where(Face.photo_id == photo_id)
        )
        return list(result.scalars().all())

    async def count_by_photo_id(self, photo_id: str) -> int:
        result = await self.db.execute(
            select(func.count(Face.id)).where(Face.photo_id == photo_id)
        )
        return result.scalar() or 0

    async def get_all_faces(self) -> list[Face]:
        result = await self.db.execute(select(Face))
        return list(result.scalars().all())

    async def get_by_face_ids(self, face_ids: list[str]) -> list[Face]:
        result = await self.db.execute(
            select(Face).where(Face.face_id.in_(face_ids))
        )
        return list(result.scalars().all())

    async def get_embeddings_by_photo_ids(self, photo_ids: list[str]) -> dict[str, list[tuple[str, np.ndarray, float]]]:
        result = await self.db.execute(
            select(Face).where(Face.photo_id.in_(photo_ids))
        )
        faces = result.scalars().all()
        grouped: dict[str, list[tuple[str, np.ndarray, float]]] = {}
        for face in faces:
            if face.photo_id not in grouped:
                grouped[face.photo_id] = []
            grouped[face.photo_id].append((
                face.face_id,
                bytes_to_embed(face.embedding_vector),
                face.confidence,
            ))
        return grouped

    async def delete_by_photo_id(self, photo_id: str):
        await self.db.execute(
            delete(Face).where(Face.photo_id == photo_id)
        )
        await self.db.commit()

    async def delete_all(self):
        await self.db.execute(delete(Face))
        await self.db.commit()

    async def count_all(self) -> int:
        result = await self.db.execute(select(func.count(Face.id)))
        return result.scalar() or 0
