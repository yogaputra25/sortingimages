from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from app.database import Base


class Photo(Base):
    __tablename__ = "photos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    photo_id = Column(String(36), unique=True, nullable=False, index=True)
    file_name = Column(String(255), nullable=False)
    object_name = Column(String(512), nullable=False)
    session_id = Column(String(64), default="default")
    created_at = Column(DateTime, server_default=func.now())
