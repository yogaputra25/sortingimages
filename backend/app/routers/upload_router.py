import uuid
import asyncio
import numpy as np
from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db, async_session
from app.models.response_model import UploadResponse
from app.repositories.photo_repository import PhotoRepository
from app.repositories.face_repository import FaceRepository
from app.services.storage import upload_original, upload_thumbnail
from app.services.face_detection import detect_faces_from_buffer
from app.services.thumbnail import generate_thumbnail_from_buffer
from app.services import index_service
from app.config import settings
from app.utils.exceptions import UploadError
from app.utils.logger import logger

router = APIRouter()


def _generate_face_id() -> str:
    return uuid.uuid4().hex[:12]


async def _process_faces_background(
    file_id: str,
    session_id: str,
    image_data: bytes,
):
    """
    Background task: detect faces, generate thumbnail, save to DB, update FAISS.
    Runs after the upload response is sent to the client.
    """
    try:
        thumb_data = generate_thumbnail_from_buffer(image_data)
        upload_thumbnail(session_id, file_id, thumb_data)

        faces = detect_faces_from_buffer(
            image_data,
            confidence_threshold=settings.FACE_CONFIDENCE_THRESHOLD,
        )

        new_embeddings = []
        new_face_ids = []

        async with async_session() as db:
            face_repo = FaceRepository(db)

            for face_data in faces:
                face_id = _generate_face_id()
                bbox = face_data["bbox"]
                embedding = face_data["embedding"]
                conf = face_data["det_score"]
                emb_np = np.array(embedding, dtype=np.float32)

                await face_repo.create(
                    face_id=face_id,
                    photo_id=file_id,
                    embedding=emb_np,
                    bbox=bbox,
                    confidence=conf,
                )
                new_embeddings.append(emb_np)
                new_face_ids.append(face_id)

        if new_embeddings:
            await index_service.incremental_update(new_embeddings, new_face_ids)

        logger.info("Background processing done for %s: %d faces", file_id, len(faces))

    except Exception as e:
        logger.error("Background processing failed for %s: %s", file_id, str(e))


@router.post("/upload", response_model=UploadResponse)
async def upload_photo(
    file: UploadFile = File(...),
    session_id: str = Form("default"),
    db: AsyncSession = Depends(get_db),
):
    """
    Upload a photo. Returns immediately after saving to MinIO + DB.
    Face detection, thumbnail, and FAISS indexing run in background.
    """
    try:
        data = await file.read()
        if not data:
            raise UploadError("Empty file")

        file_id = uuid.uuid4().hex[:12]
        filename = file.filename or "photo.jpg"
        object_name = f"{session_id}/original/{file_id}_{filename}"

        upload_original(session_id, file_id, filename, data)

        photo_repo = PhotoRepository(db)
        await photo_repo.create(
            photo_id=file_id,
            file_name=filename,
            object_name=object_name,
            session_id=session_id,
        )

        asyncio.create_task(_process_faces_background(
            file_id=file_id,
            session_id=session_id,
            image_data=data,
        ))

        logger.info("Upload queued: %s -> %s", filename, file_id)

        return UploadResponse(
            file_id=file_id,
            filename=filename,
            faces_detected=0,
            message="Upload queued, processing in background",
        )

    except UploadError:
        raise
    except Exception as e:
        logger.error("Upload failed: %s", str(e))
        raise UploadError(f"Upload failed: {str(e)}")
