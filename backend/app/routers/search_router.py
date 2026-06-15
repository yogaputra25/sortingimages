import json
import numpy as np
from fastapi import APIRouter, Depends, UploadFile, File, Form, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.repositories.photo_repository import PhotoRepository
from app.repositories.face_repository import FaceRepository
from app.services.face_detection import detect_faces_from_buffer
from app.services.search_service import SearchService
from app.services.minio_service import get_minio
from app.services import faiss_service
from app.config import settings
from app.utils.exceptions import SearchError
from app.utils.logger import logger

router = APIRouter()
BUCKET = settings.MINIO_BUCKET


@router.post("/face")
async def search_face(
    file: UploadFile = File(...),
    session_id: str = Form("default"),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    top_k: int = Query(50, ge=1, le=200),
    threshold: float = Query(0.4, ge=0.0, le=1.0),
    db: AsyncSession = Depends(get_db),
):
    """
    Search photos by face similarity.

    Upload a query face image → detect face → generate embedding →
    FAISS search → group by photo_id → highest similarity per photo →
    sort descending → paginated results.
    """
    try:
        data = await file.read()
        if not data:
            raise SearchError("Empty file")

        faces = detect_faces_from_buffer(
            data,
            confidence_threshold=settings.FACE_CONFIDENCE_THRESHOLD,
        )
        if not faces:
            return {
                "success": True,
                "total": 0,
                "page": page,
                "size": size,
                "data": [],
                "message": "No face detected in query image",
            }

        query_emb = np.array(faces[0]["embedding"], dtype=np.float32)

        photo_repo = PhotoRepository(db)
        face_repo = FaceRepository(db)
        search_svc = SearchService(faiss_service, face_repo, photo_repo)

        result = await search_svc.search(
            query_embedding=query_emb,
            top_k=top_k,
            similarity_threshold=threshold,
            page=page,
            size=size,
        )

        return result

    except SearchError:
        raise
    except Exception as e:
        logger.error("Face search failed: %s", str(e))
        raise SearchError(f"Face search failed: {str(e)}")


@router.get("/bib")
async def search_bib(
    q: str = Query("", min_length=1),
    session_id: str = "default",
):
    """
    Search photos by bib number (OCR text).

    Reads OCR results from MinIO (legacy format). New uploads should
    store OCR data in the database via the batch processing pipeline.
    """
    try:
        client = get_minio()
        prefix = f"{session_id}/results/"
        results = []

        objects = client.list_objects(BUCKET, prefix=prefix, recursive=True)
        for obj in objects:
            if not obj.object_name.endswith("_ocr.json"):
                continue
            parts = obj.object_name.split("/")[-1].split("_", 1)
            if len(parts) != 2:
                continue
            file_id = parts[0]

            try:
                response = client.get_object(BUCKET, obj.object_name)
                data = json.loads(response.read())
                response.close()
                response.release_conn()

                text = data.get("text", "")
                confidence = data.get("confidence", 0)
                if text and q.lower() in text.lower():
                    results.append({
                        "fileId": file_id,
                        "bibNumber": text,
                        "confidence": confidence,
                        "thumbnailUrl": f"/api/photos/{file_id}/thumbnail?session_id={session_id}",
                    })
            except Exception:
                continue

        results.sort(key=lambda x: x["confidence"], reverse=True)
        return {"results": results[:50]}

    except Exception as e:
        logger.error("Bib search failed: %s", str(e))
        return {"results": [], "error": str(e)}
