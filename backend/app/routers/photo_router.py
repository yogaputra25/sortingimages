import numpy as np
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.repositories.photo_repository import PhotoRepository
from app.repositories.face_repository import FaceRepository
from app.services.minio_service import get_minio
from app.services.storage import download_object, delete_photo as delete_from_minio
from app.services import faiss_service, index_service
from app.utils.exceptions import PhotoNotFoundError
from app.utils.image_utils import detect_mime
from app.config import settings

router = APIRouter()
BUCKET = settings.MINIO_BUCKET


@router.get("")
async def list_photos(
    session_id: str = "default",
    page: int = 1,
    size: int = 100,
    db: AsyncSession = Depends(get_db),
):
    repo = PhotoRepository(db)
    face_repo = FaceRepository(db)
    photos = await repo.list_by_session(session_id, skip=(page - 1) * size, limit=size)
    total = await repo.count(session_id)
    result = []
    for p in photos:
        face_count = await face_repo.count_by_photo_id(p.photo_id)
        result.append({
            "photo_id": p.photo_id,
            "file_name": p.file_name,
            "object_name": p.object_name,
            "faces_count": face_count,
            "processed": face_count > 0,
            "created_at": p.created_at.isoformat() if p.created_at else None,
        })
    return {
        "success": True,
        "total": total,
        "page": page,
        "size": size,
        "data": result,
    }


@router.get("/{photo_id}/status")
async def photo_status(photo_id: str, db: AsyncSession = Depends(get_db)):
    """Check if face processing is complete for a photo."""
    photo_repo = PhotoRepository(db)
    face_repo = FaceRepository(db)

    photo = await photo_repo.get_by_photo_id(photo_id)
    if photo is None:
        raise PhotoNotFoundError(photo_id)

    face_count = await face_repo.count_by_photo_id(photo_id)
    return {
        "success": True,
        "photo_id": photo_id,
        "processed": face_count > 0,
        "faces_count": face_count,
    }


@router.get("/groups")
async def photo_groups(session_id: str = "default", db: AsyncSession = Depends(get_db)):
    face_repo = FaceRepository(db)
    photo_repo = PhotoRepository(db)
    photos = await photo_repo.list_by_session(session_id)
    photo_ids = [p.photo_id for p in photos]

    if not photos:
        return {"groups": []}

    grouped = await face_repo.get_embeddings_by_photo_ids(photo_ids)

    if not grouped:
        return {
            "groups": [{
                "groupId": "all",
                "name": "All Photos",
                "type": "unknown",
                "photoIds": photo_ids,
            }]
        }

    file_ids_list = list(grouped.keys())
    assigned = set()
    groups = []

    for i, pid1 in enumerate(file_ids_list):
        if pid1 in assigned:
            continue
        members = [pid1]
        assigned.add(pid1)

        emb1_list = grouped[pid1]
        if not emb1_list:
            continue
        avg_emb1 = sum(e[1] for e in emb1_list) / len(emb1_list)

        for j, pid2 in enumerate(file_ids_list):
            if i >= j or pid2 in assigned:
                continue
            emb2_list = grouped[pid2]
            if not emb2_list:
                continue
            avg_emb2 = sum(e[1] for e in emb2_list) / len(emb2_list)

            n1 = np.linalg.norm(avg_emb1)
            n2 = np.linalg.norm(avg_emb2)
            if n1 > 0 and n2 > 0:
                sim = float(np.dot(avg_emb1, avg_emb2) / (n1 * n2))
                if sim > 0.4:
                    members.append(pid2)
                    assigned.add(pid2)

        group_id = f"group_{len(groups)}"
        groups.append({
            "groupId": group_id,
            "name": f"Person {len(groups) + 1}",
            "type": "face",
            "photoIds": members,
        })

    unassigned = list(set(photo_ids) - assigned)
    if unassigned:
        groups.append({
            "groupId": "unassigned",
            "name": "Unassigned",
            "type": "unknown",
            "photoIds": unassigned,
        })

    return {"groups": groups}


@router.get("/{photo_id}")
async def get_photo_detail(photo_id: str, db: AsyncSession = Depends(get_db)):
    photo_repo = PhotoRepository(db)
    face_repo = FaceRepository(db)

    photo = await photo_repo.get_by_photo_id(photo_id)
    if photo is None:
        raise PhotoNotFoundError(photo_id)

    faces = await face_repo.get_by_photo_id(photo_id)

    return {
        "success": True,
        "photo": {
            "photo_id": photo.photo_id,
            "file_name": photo.file_name,
            "object_name": photo.object_name,
            "created_at": photo.created_at.isoformat() if photo.created_at else None,
        },
        "faces": [
            {
                "face_id": f.face_id,
                "photo_id": f.photo_id,
                "bbox": [f.bbox_x1, f.bbox_y1, f.bbox_x2, f.bbox_y2],
                "confidence": f.confidence,
            }
            for f in faces
        ],
        "similarity": None,
    }


def _find_original_key(file_id: str, session_id: str) -> str | None:
    client = get_minio()
    prefix = f"{session_id}/original/"
    try:
        objects = client.list_objects(BUCKET, prefix=prefix, recursive=True)
        for obj in objects:
            parts = obj.object_name.split("/")[-1].split("_", 1)
            if len(parts) == 2 and parts[0] == file_id:
                return obj.object_name
    except Exception:
        pass
    return None


@router.get("/{photo_id}/thumbnail")
async def get_thumbnail(photo_id: str, session_id: str = "default"):
    try:
        key = f"{session_id}/thumbnails/{photo_id}.jpg"
        data = download_object(key)
        return Response(content=data, media_type="image/jpeg")
    except Exception:
        pass

    orig_key = _find_original_key(photo_id, session_id)
    if orig_key:
        try:
            data = download_object(orig_key)
            mime = detect_mime(data)
            return Response(content=data, media_type=mime)
        except Exception:
            pass

    raise HTTPException(status_code=404, detail="Photo not found")


@router.get("/{photo_id}/download")
async def download_photo(photo_id: str, session_id: str = "default"):
    orig_key = _find_original_key(photo_id, session_id)
    if orig_key is None:
        raise HTTPException(status_code=404, detail="Photo not found")
    try:
        data = download_object(orig_key)
        mime = detect_mime(data)
        return Response(content=data, media_type=mime)
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Photo not found: {str(e)}")


@router.delete("/{photo_id}")
async def delete_photo(photo_id: str, session_id: str = "default", db: AsyncSession = Depends(get_db)):
    photo_repo = PhotoRepository(db)
    face_repo = FaceRepository(db)

    photo = await photo_repo.get_by_photo_id(photo_id)
    if photo is None:
        raise PhotoNotFoundError(photo_id)

    await face_repo.delete_by_photo_id(photo_id)
    await photo_repo.delete_by_photo_id(photo_id)
    delete_from_minio(session_id, photo_id, photo.file_name)

    faiss_service.clear()
    try:
        await index_service.rebuild_index()
    except Exception:
        pass

    return {"success": True, "message": "Photo deleted"}
