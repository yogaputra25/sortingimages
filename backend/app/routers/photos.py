import json
import os
import numpy as np
import mimetypes
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from app.services.storage import delete_photo, list_photos_in_session, download_object
from app.services.minio_service import get_minio

BUCKET = os.getenv("MINIO_BUCKET", "photos")


def _detect_mime(data: bytes, default: str = "image/jpeg") -> str:
    if data[:4] == b'\x89PNG':
        return "image/png"
    if data[:2] in (b'\xff\xd8',):
        return "image/jpeg"
    if data[:4] == b'RIFF' and data[8:12] == b'WEBP':
        return "image/webp"
    return default

router = APIRouter()


@router.get("")
async def list_photos(session_id: str = "default"):
    photos = list_photos_in_session(session_id)
    return {"photos": photos}


@router.get("/groups")
async def photo_groups(session_id: str = "default"):
    client = get_minio()
    prefix = f"{session_id}/results/"
    face_data: dict[str, list[float]] = {}
    all_file_ids: set[str] = set()

    try:
        objects = client.list_objects(BUCKET, prefix=prefix, recursive=True)
        for obj in objects:
            name = obj.object_name
            parts = name.split("/")[-1].split("_", 1)
            if len(parts) != 2:
                continue
            file_id = parts[0]
            result_type = parts[1].replace(".json", "")
            response = client.get_object(BUCKET, obj.object_name)
            data = json.loads(response.read())
            response.close()
            response.release_conn()
            if result_type == "face" and "faces" in data and data["faces"]:
                emb = data["faces"][0].get("embedding", [])
                if emb:
                    face_data[file_id] = emb
    except Exception:
        pass

    original_objects = client.list_objects(BUCKET, prefix=f"{session_id}/original/", recursive=True)
    all_file_ids = set()
    for obj in original_objects:
        parts = obj.object_name.split("/")[-1].split("_", 1)
        if len(parts) == 2:
            all_file_ids.add(parts[0])

    if not face_data:
        return {"groups": [{"groupId": "all", "name": "All Photos", "type": "unknown", "photoIds": list(all_file_ids)}]}

    file_ids_list = list(face_data.keys())
    assigned = set()
    groups = []

    for i, fid1 in enumerate(file_ids_list):
        if fid1 in assigned:
            continue
        emb1 = np.array(face_data[fid1])
        members = [fid1]
        assigned.add(fid1)
        for j, fid2 in enumerate(file_ids_list):
            if i >= j or fid2 in assigned:
                continue
            emb2 = np.array(face_data[fid2])
            sim = float(np.dot(emb1, emb2) / (np.linalg.norm(emb1) * np.linalg.norm(emb2) + 1e-8))
            if sim > 0.4:
                members.append(fid2)
                assigned.add(fid2)
        group_id = f"group_{len(groups)}"
        groups.append({"groupId": group_id, "name": f"Person {len(groups) + 1}", "type": "face", "photoIds": members})

    unassigned = list(all_file_ids - assigned)
    if unassigned:
        groups.append({"groupId": "unassigned", "name": "Unassigned", "type": "unknown", "photoIds": unassigned})

    return {"groups": groups}


def _find_original_key(file_id: str, session_id: str, filename: str = "") -> str | None:
    client = get_minio()
    prefix = f"{session_id}/original/"
    exact = f"{prefix}{file_id}_{filename}" if filename else ""
    try:
        if exact:
            download_object(exact)
            return exact
    except Exception:
        pass
    try:
        objects = client.list_objects(BUCKET, prefix=prefix, recursive=True)
        for obj in objects:
            parts = obj.object_name.split("/")[-1].split("_", 1)
            if len(parts) == 2 and parts[0] == file_id:
                return obj.object_name
    except Exception:
        pass
    return None


@router.get("/{file_id}/download")
async def download_photo(file_id: str, session_id: str = "default", filename: str = "photo.jpg"):
    key = _find_original_key(file_id, session_id, filename)
    if key is None:
        raise HTTPException(status_code=404, detail="Photo not found")
    try:
        data = download_object(key)
        mime = _detect_mime(data)
        return Response(content=data, media_type=mime)
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Photo not found: {str(e)}")


@router.get("/{file_id}/thumbnail")
async def thumbnail_photo(file_id: str, session_id: str = "default", filename: str = "photo.jpg"):
    try:
        key = f"{session_id}/thumbnails/{file_id}.jpg"
        data = download_object(key)
        mime = _detect_mime(data)
        return Response(content=data, media_type=mime)
    except Exception:
        pass
    key = _find_original_key(file_id, session_id, filename)
    if key is None:
        raise HTTPException(status_code=404, detail="Photo not found")
    try:
        data = download_object(key)
        mime = _detect_mime(data)
        return Response(content=data, media_type=mime)
    except Exception:
        raise HTTPException(status_code=404, detail="Photo not found")


@router.delete("/{file_id}")
async def delete_photo_endpoint(file_id: str, session_id: str = "default", filename: str = "photo.jpg"):
    delete_photo(session_id, file_id, filename)
    return {"status": "deleted"}
