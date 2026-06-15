from pydantic import BaseModel
from typing import Optional


class PhotoRecord(BaseModel):
    fileId: str
    filename: str
    sessionId: str
    originalKey: str
    thumbnailKey: str
    processing: dict = {}
    group: Optional[str] = None
    bibNumber: Optional[str] = None


class GroupRecord(BaseModel):
    groupId: str
    name: str
    type: str  # "face" | "bib" | "unknown"
    photoIds: list[str]


class PresignedResponse(BaseModel):
    uploadUrl: str
    fileId: str


class UploadConfirm(BaseModel):
    fileId: str
    sessionId: str
    filename: str


class ProcessStatus(BaseModel):
    fileId: str
    status: str  # "pending" | "processing" | "done" | "error"
    face: Optional[dict] = None
    ocr: Optional[dict] = None
    color: Optional[dict] = None


class SearchBibResult(BaseModel):
    fileId: str
    bibNumber: str
    confidence: float
    thumbnailUrl: str
    groupName: Optional[str] = None


class SearchFaceResult(BaseModel):
    fileId: str
    similarity: float
    thumbnailUrl: str
    groupName: Optional[str] = None


class ExportRequest(BaseModel):
    groups: dict[str, list[str]]
