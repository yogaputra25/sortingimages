import io
import uuid
import json
from datetime import timedelta
from minio import Minio
from app.services.minio_service import get_minio
from app.config import settings

BUCKET = settings.MINIO_BUCKET


def generate_file_id() -> str:
    return uuid.uuid4().hex[:12]


def get_session_path(session_id: str) -> str:
    return f"{session_id}"


def presigned_upload_url(session_id: str, file_id: str, filename: str) -> str:
    client = get_minio()
    key = f"{get_session_path(session_id)}/original/{file_id}_{filename}"
    url = client.presigned_put_object(BUCKET, key, expires=timedelta(hours=1))
    return url


def presigned_download_url(session_id: str, file_id: str, filename: str) -> str:
    client = get_minio()
    key = f"{get_session_path(session_id)}/original/{file_id}_{filename}"
    url = client.presigned_get_object(BUCKET, key, expires=timedelta(hours=1))
    return url


def get_object_path(session_id: str, file_id: str, prefix: str, filename: str) -> str:
    return f"{get_session_path(session_id)}/{prefix}/{file_id}_{filename}"


def _detect_mime(data: bytes) -> str:
    if data[:4] == b'\x89PNG':
        return "image/png"
    if data[:2] in (b'\xff\xd8',):
        return "image/jpeg"
    if data[:4] == b'RIFF' and data[8:12] == b'WEBP':
        return "image/webp"
    return "image/jpeg"


def upload_original(session_id: str, file_id: str, filename: str, data: bytes):
    client = get_minio()
    key = f"{get_session_path(session_id)}/original/{file_id}_{filename}"
    client.put_object(BUCKET, key, io.BytesIO(data), len(data), content_type=_detect_mime(data))


def upload_thumbnail(session_id: str, file_id: str, data: bytes):
    client = get_minio()
    key = f"{get_session_path(session_id)}/thumbnails/{file_id}.jpg"
    client.put_object(BUCKET, key, io.BytesIO(data), len(data), content_type="image/jpeg")


def upload_result_json(session_id: str, file_id: str, result_type: str, data: dict):
    client = get_minio()
    key = f"{get_session_path(session_id)}/results/{file_id}_{result_type}.json"
    body = json.dumps(data).encode()
    client.put_object(BUCKET, key, io.BytesIO(body), len(body), content_type="application/json")


def delete_photo(session_id: str, file_id: str, filename: str):
    client = get_minio()
    prefix = get_session_path(session_id)
    keys = [
        f"{prefix}/original/{file_id}_{filename}",
        f"{prefix}/thumbnails/{file_id}.jpg",
        f"{prefix}/results/{file_id}_face.json",
        f"{prefix}/results/{file_id}_ocr.json",
        f"{prefix}/results/{file_id}_color.json",
    ]
    for k in keys:
        try:
            client.remove_object(BUCKET, k)
        except Exception:
            pass


def list_photos_in_session(session_id: str) -> list[dict]:
    client = get_minio()
    prefix = f"{get_session_path(session_id)}/original/"
    objects = client.list_objects(BUCKET, prefix=prefix, recursive=True)
    photos = []
    for obj in objects:
        photos.append({
            "key": obj.object_name,
            "size": obj.size,
            "lastModified": obj.last_modified.isoformat() if obj.last_modified else "",
        })
    return photos


def download_object(key: str) -> bytes:
    client = get_minio()
    response = client.get_object(BUCKET, key)
    data = response.read()
    response.close()
    response.release_conn()
    return data
