from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime


class PhotoResponse(BaseModel):
    photo_id: str
    file_name: str
    object_name: str
    created_at: Optional[datetime] = None


class FaceResponse(BaseModel):
    face_id: str
    photo_id: str
    bbox: list[float]
    confidence: float


class SearchResultItem(BaseModel):
    photo_id: int
    similarity: float
    image_url: str
    faces_count: int


class SearchResponse(BaseModel):
    success: bool = True
    total: int
    page: int
    size: int
    data: list[SearchResultItem]


class PhotoDetailResponse(BaseModel):
    success: bool = True
    photo: PhotoResponse
    faces: list[FaceResponse]
    similarity: Optional[float] = None


class ApiResponse(BaseModel):
    success: bool = True
    message: str = ""
    data: Optional[Any] = None


class UploadResponse(BaseModel):
    success: bool = True
    file_id: str
    filename: str
    faces_detected: int
    message: str = ""
