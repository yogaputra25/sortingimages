from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.photo_model import Photo


class PhotoRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, photo_id: str, file_name: str, object_name: str, session_id: str = "default") -> Photo:
        photo = Photo(
            photo_id=photo_id,
            file_name=file_name,
            object_name=object_name,
            session_id=session_id,
        )
        self.db.add(photo)
        await self.db.commit()
        await self.db.refresh(photo)
        return photo

    async def get_by_photo_id(self, photo_id: str) -> Photo | None:
        result = await self.db.execute(
            select(Photo).where(Photo.photo_id == photo_id)
        )
        return result.scalar_one_or_none()

    async def get_by_id(self, id: int) -> Photo | None:
        result = await self.db.execute(
            select(Photo).where(Photo.id == id)
        )
        return result.scalar_one_or_none()

    async def list_by_session(self, session_id: str, skip: int = 0, limit: int = 100) -> list[Photo]:
        result = await self.db.execute(
            select(Photo)
            .where(Photo.session_id == session_id)
            .order_by(Photo.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def list_all(self, skip: int = 0, limit: int = 100) -> list[Photo]:
        result = await self.db.execute(
            select(Photo)
            .order_by(Photo.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def count(self, session_id: str | None = None) -> int:
        query = select(Photo)
        if session_id:
            query = query.where(Photo.session_id == session_id)
        result = await self.db.execute(query)
        return len(list(result.scalars().all()))

    async def delete_by_photo_id(self, photo_id: str):
        await self.db.execute(
            delete(Photo).where(Photo.photo_id == photo_id)
        )
        await self.db.commit()

    async def get_photo_ids_by_ids(self, ids: list[int]) -> dict[int, str]:
        result = await self.db.execute(
            select(Photo.id, Photo.photo_id).where(Photo.id.in_(ids))
        )
        return {row.id: row.photo_id for row in result.all()}

    async def get_by_photo_ids(self, photo_ids: list[str]) -> dict[str, Photo]:
        result = await self.db.execute(
            select(Photo).where(Photo.photo_id.in_(photo_ids))
        )
        return {p.photo_id: p for p in result.scalars().all()}
