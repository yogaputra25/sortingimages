import json
import io
import asyncio
from fastapi import APIRouter
from app.config import settings
from app.services.thumbnail import generate_thumbnail, upload_thumbnail
from app.services.face_detection import detect_faces
from app.services.ocr import read_bib_number
from app.services.color_extraction import extract_dominant_colors
from app.services.storage import upload_result_json
from app.routers.ws import broadcast_progress

router = APIRouter()
BUCKET = settings.MINIO_BUCKET

_process_status: dict[str, dict] = {}


@router.post("/batch")
async def process_batch(session_id: str = "default"):
    from app.services.minio_service import get_minio
    client = get_minio()
    prefix = f"{session_id}/original/"
    objects = client.list_objects(BUCKET, prefix=prefix, recursive=True)

    file_ids = []
    for obj in objects:
        name = obj.object_name
        parts = name.split("/")[-1].split("_", 1)
        if len(parts) == 2:
            file_id, filename = parts
            file_ids.append((file_id, filename))

    for fid, fname in file_ids:
        _process_status[fid] = {"status": "pending"}

    async def process_all():
        for fid, fname in file_ids:
            _process_status[fid] = {"status": "processing"}
            await broadcast_progress({"fileId": fid, "status": "processing", "type": "face"})

            try:
                faces = detect_faces(session_id, fid, fname)
                upload_result_json(session_id, fid, "face", {"faces": faces})
                _process_status[fid]["faces"] = faces

                face_bbox = faces[0]["bbox"] if faces else None

                thumb_data = generate_thumbnail(session_id, fid, fname)
                upload_thumbnail(session_id, fid, thumb_data)

                ocr_result = read_bib_number(session_id, fid, fname, face_bbox)
                upload_result_json(session_id, fid, "ocr", ocr_result)
                _process_status[fid]["ocr"] = ocr_result

                colors = extract_dominant_colors(session_id, fid, fname, face_bbox) if faces else []
                upload_result_json(session_id, fid, "color", {"colors": colors})
                _process_status[fid]["colors"] = colors

                _process_status[fid] = {"status": "done"}
                await broadcast_progress({"fileId": fid, "status": "done"})
            except Exception as e:
                _process_status[fid] = {"status": "error", "error": str(e)}
                await broadcast_progress({"fileId": fid, "status": "error", "error": str(e)})

        await broadcast_progress({"status": "all_done"})

    asyncio.create_task(process_all())
    return {"status": "queued", "count": len(file_ids)}


@router.get("/status/{file_id}")
async def process_status(file_id: str):
    status = _process_status.get(file_id, {"status": "not_found"})
    return {"fileId": file_id, **status}
