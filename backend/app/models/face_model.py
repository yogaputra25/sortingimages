from sqlalchemy import Column, Integer, String, Float, LargeBinary, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.database import Base


class Face(Base):
    __tablename__ = "faces"

    id = Column(Integer, primary_key=True, autoincrement=True)
    face_id = Column(String(36), unique=True, nullable=False, index=True)
    photo_id = Column(String(36), ForeignKey("photos.photo_id"), nullable=False, index=True)
    embedding_vector = Column(LargeBinary, nullable=False)
    bbox_x1 = Column(Float)
    bbox_y1 = Column(Float)
    bbox_x2 = Column(Float)
    bbox_y2 = Column(Float)
    confidence = Column(Float)
    created_at = Column(DateTime, server_default=func.now())
